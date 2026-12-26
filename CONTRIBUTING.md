# Contributing

Thanks for helping make LDM Decision Bench more accurate.

| You want to | Do this |
| --- | --- |
| Report a wrong answer key | Open an issue with the row id and why the gold answer is wrong. Confirmed errors are fixed in the next corpus version; rows never change in place. |
| Report a license or privacy problem with a row | See [SECURITY.md](SECURITY.md). |
| Add a model to the harness config | Open a pull request that adds an entry to `config/models.json`. See [docs/running.md](docs/running.md#choose-a-model). |
| Report a harness bug | Open an issue with the command, the error and the corpus sha256 from your run. |

## Checks

```sh
pip install -e '.[images]'                 # Pillow, the only package that the tests need
python3 -m unittest discover -s tests -v   # uses a local fake endpoint; never calls a model
python3 -m ldm_bench validate         # needs the dataset in data/ldm/public (see README)
```

Do not train or fine-tune on LDM Decision Bench rows, and keep the canary GUID in any copy (see the dataset card).
