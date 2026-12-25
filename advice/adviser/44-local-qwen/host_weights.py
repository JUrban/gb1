"""Measure Linux file residency for the pinned GPU server. Opt in to temporary mlock."""
from __future__ import annotations

import argparse
import ctypes as C
from contextlib import contextmanager
import json
import mmap
import os
from pathlib import Path
import resource
import sys
import time

MIB = 1024**2
NAME = "Qwen4-35B-A3B-Q5_K_M.gguf"
SIZE = 40837766432
# Exact offsets of the two read-only, file-backed, page-aligned host mappings.
REGIONS = (("token", 0x3ad925000, 0x3c2695000), ("per_layer", 0x1a060000, 0x3ad925000))
LIMIT = sum(end-start for _, start, end in REGIONS)
PAGE = 4096


def require(value, message):
    if not value:
        raise ValueError(message)


def extents(lines, path, inode):
    """Match both the exact resolved path and inode. Btrfs device numbers can differ."""
    found = []
    for line in lines:
        fields = line.rstrip("\n").split(None, 5)
        if len(fields) != 6 or fields[-1] != str(path) or int(fields[4]) != inode:
            continue
        lo, hi = (int(x, 16) for x in fields[0].split("-"))
        start = int(fields[2], 16)
        if hi-lo == PAGE and start+PAGE >= SIZE:
            continue
        require(fields[1] == "r--s" and hi > lo, "unexpected mapping permissions or size")
        found.append((start, start+hi-lo))
    require(sorted(found) == sorted((a, b) for _, a, b in REGIONS), "expected two GPU host ranges")


def check(proc, path, stat):
    require(proc.stat().st_uid == os.getuid() and (proc/"comm").read_text().strip() == "llama-server",
            "expected your local llama-server")
    require(os.path.samestat(path.stat(), stat) and path.stat().st_size == SIZE, "model file changed")
    extents((proc/"maps").read_text(errors="replace").splitlines(), path, stat.st_ino)


def syscall(success):
    if not success:
        err = C.get_errno()
        raise OSError(err, os.strerror(err))


@contextmanager
def mapped(lib, file, start, n):
    """Use a shared, read-only mapping. No writable views or private copies."""
    lib.mmap.restype = C.c_void_p
    addr = lib.mmap(None, C.c_size_t(n), mmap.PROT_READ, mmap.MAP_SHARED, file.fileno(), C.c_longlong(start))
    syscall(addr != C.c_void_p(-1).value)
    try:
        yield addr
    finally:
        syscall(lib.munmap(C.c_void_p(addr), C.c_size_t(n)) == 0)


def resident(lib, addr, n):
    v = (C.c_ubyte*(n//PAGE))()
    syscall(lib.mincore(C.c_void_p(addr), C.c_size_t(n), v) == 0)
    return sum(x & 1 for x in v)*PAGE


def measure(lib, f):
    result = {}
    for key, start, end in REGIONS:
        with mapped(lib, f, start, end-start) as addr:
            result[key] = dict(total=end-start, resident=resident(lib, addr, end-start))
    return result


def memory():
    fields = {line.split(":")[0]: int(line.split()[1])*1024
              for line in Path("/proc/meminfo").read_text().splitlines() if line.startswith(("MemFree:", "MemAvailable:"))}
    return fields["MemAvailable"], fields["MemFree"]


def pressure(name):
    p = Path("/proc/pressure")/name
    return float(p.read_text().split("avg10=")[1].split()[0]) if p.is_file() else 0.


def chunks(cap):
    require(type(cap) is int and 0 < cap <= LIMIT and cap % PAGE == 0, "invalid byte limit")
    for _, start, end in REGIONS:
        for pos in range(start, end, 2*MIB):
            n = min(2*MIB, end-pos, cap)
            yield pos, n
            cap -= n
            if cap == 0:
                return


def hold(lib, f, cap, reserve, seconds, verify):
    lock_limit = resource.getrlimit(resource.RLIMIT_MEMLOCK)[0]
    require(lock_limit == resource.RLIM_INFINITY or lock_limit >= cap, "insufficient per-process memlock limit")
    require(memory()[0] >= reserve+cap, "insufficient available memory for requested reserve and cap")
    until = time.monotonic()+seconds
    start, end = REGIONS[-1][1], REGIONS[0][2]
    with mapped(lib, f, start, end-start) as addr:
        total = 0
        last_check = 0.
        for pos, n in chunks(cap):
            while time.monotonic() < until:
                if time.monotonic()-last_check >= 2.:
                    verify()
                    last_check = time.monotonic()
                avail, free = memory()
                require(avail >= reserve, "memory reserve reached, releasing locks")
                if free >= 4096*MIB and pressure("memory") < 30 and pressure("io") < 36:
                    break
                time.sleep(2)
            else:
                return
            syscall(lib.mlock(C.c_void_p(addr+pos-start), C.c_size_t(n)) == 0)
            total += n
            if total == cap or total//(1024*MIB) != (total-n)//(1024*MIB):
                print(json.dumps({"held_bytes": total}), flush=True)
            time.sleep(.045 if pressure("io") > 10 else .02)
        while time.monotonic() < until:
            verify()
            require(memory()[0] >= reserve, "memory reserve reached, releasing locks")
            time.sleep(min(5., max(0., until-time.monotonic())))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pid", type=int, required=True)
    p.add_argument("--model", type=Path, required=True)
    p.add_argument("--hold", action="store_true", help="hold pages until exit or resource guard")
    p.add_argument("--cap-mib", type=int, default=(LIMIT+MIB-1)//MIB)
    p.add_argument("--reserve-mib", type=int, default=51200)
    p.add_argument("--seconds", type=int, default=57600)
    a = p.parse_args()
    require(sys.platform == "linux" and mmap.PAGESIZE == PAGE and C.sizeof(C.c_void_p) == 8,
            "requires Linux with 64-bit addresses and 4 KiB pages")
    require(a.pid > 0 and a.cap_mib > 0 and a.reserve_mib > 0 and a.seconds > 0, "expected positive options")
    proc, path = Path("/proc")/str(a.pid), a.model.resolve(strict=True)
    require(path.name == NAME and path.stat().st_size == SIZE, "expected the pinned Q5_K_M file")
    lib = C.CDLL(None, use_errno=True)
    with path.open("rb") as f:
        stat = os.fstat(f.fileno())
        require(stat.st_uid == os.getuid() or os.access(path, os.W_OK),
                "mincore may report every page present for an unrelated read-only file")

        def verify():
            check(proc, path, stat)
        verify()
        print(json.dumps(measure(lib, f)), flush=True)
        if a.hold:
            hold(lib, f, min(a.cap_mib*MIB, LIMIT), a.reserve_mib*MIB, a.seconds, verify)


if __name__ == "__main__":
    main()
