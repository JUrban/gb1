"""Read only the new targets in the paired study, without any key or earlier answer."""
from argparse import ArgumentParser
from pathlib import Path
from h19_read import cases, execute, require

PACKET = "874339d56c6895742b90bc37f8075fbb7f4555f7ae0cf41e3b771ce482f7fa25"


def targets(jobs, count):
    selected = [(k, v) for k, v in jobs if k.startswith("target/")]
    expected = {f"target/{order}/{n:03}" for n in range(1, count+1) for order in ("forward","reverse")}
    require(len(selected) == 2*count and {k for k,_ in selected} == expected and
            all(len(req["images"]) == 2 for _,req in selected), "Wrong new requests")
    return selected


def study(packet, out, mode):
    jobs = targets(cases(packet, expected=PACKET, count=32), 32)
    return execute(jobs, out, mode, PACKET)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("prepare", "read", "replay"))
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--packet", type=Path, required=True)
    study(**vars(p.parse_args()))
