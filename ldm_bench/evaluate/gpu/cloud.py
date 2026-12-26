"""The GPU route, seen from here: pack the requests, start a job, watch and steer it, hand it the private cases, score the replies, and delete every copy of the cases.

All model settings come from models.json. The job is given no token, because the makers' own code runs in it. Private cases are never on the machine at the start: they come
through a bucket of the job's own, after the network lock, and only those that the job's models can read. The time limit is also the limit on what a job can cost."""
import collections, gzip, hashlib, json, os, tarfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ldm_bench.scoring import normalize_answers, score

from .. import registry, requests as Q
from ..rules import fits, shown

HERE = Path(__file__).parent; FILES = [HERE / "job.py", HERE / "engines.py", HERE / "guard.py", HERE.parent / "rules.py", HERE.parent / "models.json"]
# The wipe must not be able to end its own shell: `pkill -f glide.server` matches the shell that runs this very line, the shell then left with status 1 and the deletions after it were skipped (every job of 25 December; CHANGELOG, 12-25 13:10 UTC).
# So the patterns are written so that they do not match themselves, and the wipe ignores the signals first. "wiped" in the job's log is the proof that it ran to its end.
CLEAN = "wipe() { trap '' TERM INT; pkill -f '[g]lide.server'; pkill -f '[k]ev.serve'; rm -rf /work ~/.cache /tmp/* /root/.cache; echo wiped; }; trap wipe EXIT; trap 'exit 1' TERM INT; export HF_HUB_DISABLE_TELEMETRY=1 DO_NOT_TRACK=1; "
BASE = CLEAN + "apt-get -qq update >/dev/null && apt-get -qq install -y git ffmpeg libsndfile1 procps >/dev/null || exit 1; "
ENV = "mkdir -p /work/{engine} && cd /work/{engine} && uv venv -q --seed --python {py} env && . env/bin/activate && if [ -f /pack/locks/{engine}.txt ]; then export UV_CONSTRAINT=/pack/locks/{engine}.txt; fi && "
EYES = {"id": "gpu", "reads": ["image", "video", "audio"]}   # the pack is made for a model that reads everything; rules.shown takes away what one does not read


def api():
    from huggingface_hub import HfApi
    return HfApi(token=os.environ["HF_TOKEN"])


def checksum(f):
    with open(f, "rb") as g: return hashlib.file_digest(g, "sha256").hexdigest()


def replies(f): return map(json.loads, gzip.open(f, "rt"))


# ---- packing ----
def request(root, sp, r, eyes=EYES):
    """What a model may see, without right answers or the row's id."""
    b = Q.decision(root, eyes, sp, r); b.pop("model"); z = json.dumps({"key": Q.key(r["id"]), "needs": sorted(Q.needs(r)), "body": b}, ensure_ascii=False); assert r["id"] not in z; return z


def trial(L):
    """The keys of the trial: for each kind of input the longest cases and some usual ones, and the cases with the most options: the dear and the odd ones come first."""
    G = {}; K = []
    for z in L: G.setdefault(tuple(z["needs"]), []).append(z)
    for v in G.values(): v.sort(key=lambda z: -z["size"]); K += v[:2] + v[len(v) // 2:len(v) // 2 + 2]
    return list(dict.fromkeys(z["key"] for z in K + sorted(L, key=lambda z: -z["options"])[:2] + sorted(L, key=lambda z: -z["size"])[:2]))


def pack(root, T, out, split, quick=(), workers=4, models=()):
    """Writes SPLIT.jsonl.gz and counts.json, and for the public split also the trial and the speed test (the row ids in `quick`).
    With `models`, only the cases that one of them gets. If none of them takes pictures, video or sound, the cases are written in the text form that such a model gets, so no media file is needed here;
    the pack then equals slim() of the whole pack. For one model that is run again later, this keeps the pack a hundredth of the whole."""
    eyes = EYES if not models or any(m["reads"] for m in models) else {"id": "gpu", "reads": []}
    T = [r for sp, r in T if sp == split and Q.asked(r) and (not models or any(fits(m, Q.needs(r)) for m in models))]; f = Path(out) / f"{split}.jsonl.gz"; f.parent.mkdir(parents=True, exist_ok=True); S = []; Z = []; quick = {Q.key(i) for i in quick}
    with gzip.open(f, "wt", compresslevel=1) as g, ThreadPoolExecutor(workers) as ex:
        for i in range(0, len(T), 64):
            for z in ex.map(lambda r: request(root, split, r, eyes), T[i:i + 64]):
                g.write(z + "\n"); x = json.loads(z); S.append({"key": x["key"], "needs": x["needs"], "size": len(z), "options": max(len(q["criteria"]) for q in x["body"]["questions"].values())})
                if x["key"] in quick: Z.append(z + "\n")
    c = f.parent / "counts.json"; C = json.loads(c.read_text()) if c.exists() else {}; C[split] = dict(collections.Counter("+".join(x["needs"]) for x in S)); c.write_text(json.dumps(C, indent=1))
    if split == "public":
        K = set(trial(S))
        with gzip.open(f.with_name("trial.jsonl.gz"), "wt", compresslevel=1) as g: g.writelines(l for l in gzip.open(f, "rt") if json.loads(l)["key"] in K)
        with gzip.open(f.with_name("speed.jsonl.gz"), "wt", compresslevel=1) as g: g.writelines(Z)
    return C[split]


def slim(M, pack, out):
    """Copies only the cases that one of the models M gets, in the form it gets them: a text-only model's pack is a hundredth of the whole, and no job holds a case it cannot read."""
    n = 0
    with gzip.open(out, "wt", compresslevel=1) as g:
        for l in gzip.open(pack, "rt"):
            i = l.index('"needs": [') + 9; need = json.loads(l[i:l.index("]", i) + 1]); G = [m for m in M if fits(m, need)]
            if not G: continue
            x = json.loads(l); s = [shown(m, need, x["body"]["state"]) for m in G]
            if all(isinstance(y, str) for y in s): x["body"]["state"] = s[0]
            g.write(json.dumps(x, ensure_ascii=False) + "\n"); n += 1
    return n


def upload(folder):
    """The public pack and the job's files go to a private dataset; the private pack stays here. A file locks/MODEL.txt in the folder (the packages.txt that an earlier run of the model left beside its replies) goes along:
    the job then installs exactly those library versions, so that a second run differs from the first only in what was meant to change."""
    a = api(); r = registry.load()["routes"]["gpu"]["packs"]; a.create_repo(r, repo_type="dataset", private=True, exist_ok=True); assert a.repo_info(r, repo_type="dataset").private
    from huggingface_hub import CommitOperationAdd as Add
    a.create_commit(r, [Add(f.name, str(f)) for f in [*(Path(folder) / x for x in ("public.jsonl.gz", "trial.jsonl.gz", "speed.jsonl.gz", "counts.json")), *FILES] if f.exists()] + [Add(f"locks/{f.name}", str(f)) for f in sorted((Path(folder) / "locks").glob("*.txt"))], commit_message="Pack and job", repo_type="dataset")


# ---- starting ----
def late(names): return "esube-ai/ldm-bench-gpu-late-" + names[0].replace(".", "-")


def folder(name, part=None): return f"{name}-part{part.replace('/', 'of')}" if part else name


def one(m, share, hours, private, again=False, part=None, done=()):
    """Set-up and run of one model, in a Python environment of its own."""
    e = m["name"]; more = " --trial /pack/trial.jsonl.gz" + ("" if part and not part.startswith("1/") else " --speed /pack/speed.jsonl.gz") + f" --share {share}" + (f" --part {part} --wait 40" if part else "") + (" --done " + " ".join(f"/out/{x}" for x in done) if done else "") + (" --again" if again else "") + (" --late /late" if private else "")
    return ENV.replace("{py}", m["python"]).replace("{engine}", e) + m["setup"] + " && cp /pack/guard.py $(python -c 'import site; print(site.getsitepackages()[0])')/sitecustomize.py" \
        + f" && python /pack/job.py {e} --pack /pack/public.jsonl.gz --out /out/{folder(e, part)} --hours {max(.1, hours - .3):.2f}" + more


def command(M, hours, private, again=False, part=None, done=()):
    """Several models share the GPU side by side; the job ends when the last one has, and fails if one did."""
    assert len(M) == 1 or not any(m.get("alone") for m in M), "a model with its own server runs alone"
    return BASE + "bad=0; " + " ".join(f"( {one(m, len(M), hours, private, again, part, done)} ; r=$?; touch /tmp/full-{m['name']}; exit $r ) & P{i}=$!;" for i, m in enumerate(M)) + "".join(f" wait $P{i} || {{ echo {m['name']} failed; bad=1; }};" for i, m in enumerate(M)) + " exit $bad"


def start(M, hours, private, again=False, parts=0, done=()):
    """Rents the machine, or N machines that share the run of one model. Call it only after the money was approved."""
    assert not parts or len(M) == 1
    from huggingface_hub import Volume
    w = M[0]["where"]; a = api(); more = []
    if private: b = late([f"{M[0]['name']}-parts{parts}"] if parts else [m["name"] for m in M]); a.create_bucket(b, private=True, exist_ok=True); [a.batch_bucket_files(b, delete=[x.path]) for x in a.list_bucket_tree(b)]; more = [Volume(type="bucket", source=b, mount_path="/late", read_only=True)]
    a.create_bucket(w["replies"], private=True, exist_ok=True)
    return [a.run_job(image=w["image"], command=["bash", "-c", command(M, hours, private, again, p, done)], flavor=w["flavor"], timeout=f"{round(hours * 60)}m", volumes=[Volume(type="dataset", source=w["packs"], mount_path="/pack", read_only=True), Volume(type="bucket", source=w["replies"], mount_path="/out"), *more]) for p in ([f"{i + 1}/{parts}" for i in range(parts)] or [None])]


# ---- watching and steering ----
def look(log, keep="/tmp/gpu-watch"):
    """-> {model: its reports}. New reports are added to the log file."""
    J = registry.load(); out = J["routes"]["gpu"]["replies"]; a = api(); P = {x.path for x in a.list_bucket_tree(out, recursive=True)}; have = sorted(x.split("/")[0] for x in P if x.endswith("/status.jsonl")); d = Path(keep); d.mkdir(exist_ok=True); log = Path(log)
    if have: a.download_bucket_files(out, files=[(f"{e}/status.jsonl", d / f"{e}.jsonl") for e in have])
    R = {e: [l for l in (d / f"{e}.jsonl").read_text().split("\n") if l] for e in have}; old = set(log.read_text().split("\n")) if log.exists() else set(); new = sorted({l for v in R.values() for l in v} - old, key=lambda l: json.loads(l)["at"])
    if new:
        with log.open("a") as g: g.write("\n".join(new) + "\n")
    print(time.strftime("%H:%M:%S UTC", time.gmtime()), "jobs:", [(j.id[-6:], j.status.stage) for j in a.list_jobs() if j.status.stage in ("RUNNING", "SCHEDULING")]); return {e: [json.loads(l) for l in v] for e, v in R.items()}


def locked(reports):
    """`loaded` is reported only after the lock was tried and found shut, so it must come after the newest start."""
    i = max(k for k, z in enumerate(reports) if z["stage"] == "loading"); return any(z["stage"] == "loaded" for z in reports[i:]) and reports[-1]["stage"] != "ended"


def hand_over(M, reports, pack):
    """Gives a job the private cases, once every model in it is locked. `ready`, with the checksum, goes last; the job checks it."""
    for m in M: assert m["private"], f"{m['name']} may not get private cases"; assert locked(reports[m["name"]]), f"{m['name']} is not locked"
    f = Path(pack).with_name(f"private-{M[0]['name']}.jsonl.gz"); n = slim(M, pack, f); b = late([m["name"] for m in M]); a = api(); a.batch_bucket_files(b, add=[(str(f), "private.jsonl.gz")]); a.batch_bucket_files(b, add=[(checksum(f).encode(), "ready")]); f.unlink(); return n


def tell(names, word):
    out = registry.load()["routes"]["gpu"]["replies"]
    if word == "resume": api().batch_bucket_files(out, delete=[f"{e}/pause" for e in names])
    else: api().batch_bucket_files(out, add=[(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()).encode(), f"{e}/{word}") for e in names])


def move(m, old, n, limit=1500):
    """Moves a running model to N machines that were started with `start(parts=N, done=old)`. When all have loaded it and are locked, the old machines are told to stop and save their answers;
    only then do the new ones get the go, so nothing is asked twice. The private cases are copied inside the private storage."""
    a = api(); out = registry.load()["routes"]["gpu"]["replies"]; new = [folder(m["name"], f"{i + 1}/{n}") for i in range(n)]; files = lambda e: {x.path for x in a.list_bucket_tree(out, prefix=e + "/", recursive=True)}; ends = lambda e: any("/run-" in x for x in files(e)); t = time.time()

    def ready(e):
        if f"{e}/status.jsonl" not in files(e): return False
        f = Path("/tmp") / f"move-{e}.jsonl"; a.download_bucket_files(out, files=[(f"{e}/status.jsonl", f)]); return locked([json.loads(l) for l in f.read_text().split("\n") if l])
    while not all(map(ready, new)):
        assert time.time() - t < limit, "not all new machines loaded: the old one goes on"; time.sleep(10)
    tell(old, "stop"); t = time.time()
    while not all(map(ends, old)):
        assert time.time() - t < 600, "the old machine did not end: the new ones were not started"; time.sleep(5)
    time.sleep(5); tell(new, "go"); x, b = {f.path: f for f in a.list_bucket_tree(late(old[:1]))}, late([f"{m['name']}-parts{n}"])
    for f in ("private.jsonl.gz", "ready"):
        if f in x: a.batch_bucket_files(b, copy=[("bucket", late(old[:1]), x[f].xet_hash, f)])


# ---- scoring ----
def collect(m, T, folders, out, partial=False):
    """Scores a model's replies, from one folder or from those of all machines that shared the run, with the benchmark's own rules and writes OUT/MODEL.jsonl, the same file that a hosted run writes. -> counts, missing, dollars
    If the job ran the speed test, also OUT/MODEL.speed.repeat-own-gpu.jsonl: seconds of the one-at-a-time test without a network; dollars per case are those of the full run, since an own machine is paid by the hour."""
    folders = [Path(f) for f in ([folders] if isinstance(folders, (str, Path)) else folders)]; R = [json.loads(f.read_text()) for d in folders for f in d.glob("run-*.json")]

    def read(stage):
        Y = {}
        for f in sorted(f for d in folders for f in d.glob(f"replies{stage}-*.jsonl.gz")):
            for y in replies(f):
                if y["key"] not in Y or y["status"] != "failed": Y[y["key"]] = y
        return Y
    Y = read("")
    usd = sum((z["stage_seconds"].get("full", 0) if z["arguments"].get("part") else z["answer_seconds"]) / z["shared_by"] for z in R) * m["where"]["usd_per_hour"] / 3600; share = usd / max(1, sum(y["status"] == "ok" for y in Y.values())); C = {}; missing = 0; Path(out).mkdir(parents=True, exist_ok=True)
    def row(sp, r, Y):
        """One line of the result file, or None if the case has no reply."""
        qs = Q.asked(r); skip = {q["id"]: {"label": None, "probabilities": None, "confidence": 0.0} for q in r["questions"] if q["type"] == "exact"}; A = None; k = {}
        if not fits(m, Q.needs(r)): st = "unreadable"
        elif not qs: st, A = "declined", skip
        elif Q.key(r["id"]) not in Y: return None
        else:
            y = Y[Q.key(r["id"])]; st = y["status"]; A = skip; k = {"tries": y["tries"], **({"why": y["why"]} if "why" in y else {})}
            if st == "ok":
                try: A = normalize_answers(y["reply"], {"questions": qs}, "native") | skip; k |= {"in": (y["reply"].get("usage") or {}).get("input_tokens"), "out": 0, "secs": y["secs"], "usd": share, "host": "own GPU, " + m["where"].get("name", m["where"]["flavor"])}
                except ValueError as z: st = "failed"; k["why"] = str(z)[:150]
        return {"id": r["id"], "split": sp, "task": r["task"], "status": st, "scores": score(r, A or {}) if st in ("ok", "declined", "failed", "too long") else None, **k}
    with (Path(out) / f"{m['name']}.jsonl").open("w") as g:
        for sp, r in T:
            x = row(sp, r, Y)
            if x is None: missing += 1; continue
            C[f"{sp} {x['status']}"] = C.get(f"{sp} {x['status']}", 0) + 1; g.write(json.dumps(x, ensure_ascii=False) + "\n")
    if Z := read(".speed"):
        X = [row(sp, r, Z) for sp, r in T if Q.key(r["id"]) in Z]
        (Path(out) / f"{m['name']}.speed.repeat-own-gpu.jsonl").write_text("".join(json.dumps(x | {"attempts": [{"secs": x["secs"], "usd": x["usd"]}] if "secs" in x else []}, ensure_ascii=False) + "\n" for x in X))
    assert partial or not missing, f"{missing} cases have no reply: the run is not complete"; return C, missing, usd


# ---- the end ----
def unwiped(hours=24):
    """Jobs of this route that ended in the last `hours` and whose log lacks the line the wipe prints last: on those, the deletions at the end of the job did not run to their end."""
    import datetime
    a = api(); w = registry.load()["routes"]["gpu"]; now = datetime.datetime.now(datetime.timezone.utc)
    J = [j for j in a.list_jobs() if j.flavor == w["flavor"] and j.status.stage in ("COMPLETED", "ERROR", "CANCELED") and (now - j.created_at).total_seconds() < hours * 3600]
    return [j.id for j in J if not any(str(l).strip() == "wiped" for l in a.fetch_job_logs(job_id=j.id))], len(J)


def cleanup(names, folder, store, name):
    """Order: no job may be running; the replies are copied to the private store and read back; only then the packs and the buckets are deleted, and asked for again to see that they are gone.
    A run that is repeated for one model gets its own name in the store (`--store-name`), or it would replace the replies of the first run."""
    from huggingface_hub import hf_hub_download
    a = api(); w = registry.load()["routes"]["gpu"]; assert not [j.id for j in a.list_jobs() if j.status.stage in ("RUNNING", "SCHEDULING")], "a job is still running"
    d = Path(folder); a.sync_bucket(f"hf://buckets/{w['replies']}", str(d)); have = {x.name for x in d.iterdir() if x.is_dir()}; assert have == set(names), f"the bucket holds {sorted(have)}"; t = d.with_suffix(".tar.gz")
    with tarfile.open(t, "w:gz") as g: g.add(d, "gpu-replies")
    assert not a.file_exists(store, name, repo_type="dataset"), f"{name} is in the store already: give this run its own --store-name"
    a.upload_file(path_or_fileobj=str(t), path_in_repo=name, repo_id=store, repo_type="dataset", commit_message="Replies of the GPU models"); back = hf_hub_download(store, name, repo_type="dataset", token=a.token, local_dir=str(d.parent / "check")); assert checksum(back) == checksum(t), "the stored copy differs"
    a.delete_repo(w["packs"], repo_type="dataset"); [a.delete_bucket(b.id) for b in a.list_buckets() if b.id.startswith("esube-ai/ldm-bench-gpu-late-") or b.id == w["replies"]]; time.sleep(10)
    assert not a.repo_exists(w["packs"], repo_type="dataset") and not [b.id for b in a.list_buckets() if b.id.startswith("esube-ai/ldm-bench-gpu-")], "something is left"; return checksum(t)
