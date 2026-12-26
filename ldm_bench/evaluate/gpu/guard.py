"""Installed as sitecustomize.py in the job, so every Python program there loads it. The process that runs a maker's code locks itself with lock()
once the weights are loaded and before any case is read.

The lock is a filter in the Linux kernel (seccomp). It covers compiled code as well as Python, every thread and every program started
later, and it cannot be taken off again. It refuses new network sockets, outgoing connections and messages to a named address. Answering a
request that came in on a connection already open still works, which is how the makers' servers are asked from the same machine."""
import ctypes
import os
import struct
import sys
import threading
import time

X86 = {"connect": 42, "sendto": 44, "sendmsg": 46, "sendmmsg": 307, "socket": 41, "io_uring_setup": 425, "ptrace": 101, "process_vm_writev": 311}


def program():
    """Classic BPF. Data: call number at 0, architecture at 4, arguments from 16, 8 bytes each."""
    LD, JEQ, JSET, RET = 0x20, 0x15, 0x45, 0x06; NO, YES = 0x00050000 | 1, 0x7FFF0000   # refuse with "not permitted", or allow
    P = [(LD, 0, 0, 4), (JEQ, 1, 0, 0xC000003E), (RET, 0, 0, NO), (LD, 0, 0, 0), (JSET, 0, 1, 0x40000000), (RET, 0, 0, NO)]
    for name in ("connect", "sendmmsg", "io_uring_setup", "ptrace", "process_vm_writev"): P += [(JEQ, 0, 1, X86[name]), (RET, 0, 0, NO)]
    P += [(JEQ, 0, 5, X86["socket"]), (LD, 0, 0, 16), (JEQ, 0, 1, 1), (RET, 0, 0, YES), (RET, 0, 0, NO), (RET, 0, 0, NO)]   # only sockets inside this machine (AF_UNIX)
    P += [(JEQ, 0, 6, X86["sendto"]), (LD, 0, 0, 48), (JEQ, 0, 3, 0), (LD, 0, 0, 52), (JEQ, 0, 1, 0), (RET, 0, 0, YES), (RET, 0, 0, NO)]   # an address is given: refuse
    return P + [(RET, 0, 0, YES)]


def hang_up():
    """Ends connections to other machines that a library left open while it fetched the weights."""
    import socket
    for f in os.listdir("/proc/self/fd"):
        try: s = socket.socket(fileno=os.dup(int(f)))
        except OSError: continue
        with s:
            if s.family not in (socket.AF_INET, socket.AF_INET6): continue
            try: far = s.getpeername()[0]
            except OSError: far = None
            if far and not far.startswith(("127.", "::1", "::ffff:127.")) or far is None and s.type == socket.SOCK_DGRAM:
                try: s.shutdown(socket.SHUT_RDWR)
                except OSError: pass
                if s.type == socket.SOCK_DGRAM: os.close(int(f))


def lock():
    hang_up()
    P = program(); raw = b"".join(struct.pack("HBBI", *p) for p in P); buf = ctypes.create_string_buffer(raw, len(raw))

    class Prog(ctypes.Structure): _fields_ = [("len", ctypes.c_ushort), ("filter", ctypes.c_void_p)]
    c = ctypes.CDLL(None, use_errno=True); prog = Prog(len(P), ctypes.addressof(buf))
    if c.prctl(38, 1, 0, 0, 0): raise SystemExit("no_new_privs was refused")
    if c.syscall(317, 1, 1, ctypes.byref(prog)): raise SystemExit(f"the network lock was refused: {os.strerror(ctypes.get_errno())}")   # 1: set a filter; 1: for all threads


def _watch():
    while not os.path.exists("/tmp/close"): time.sleep(.2)
    lock(); open(f"/tmp/closed-{os.getpid()}", "w").close()


if os.environ.get("LOCK_WHEN_TOLD"): threading.Thread(target=_watch, daemon=True).start()   # the makers' servers, started by gpu_run.py
