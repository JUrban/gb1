"""Log an offline replay with whole lines even when both page workers finish together."""
from argparse import ArgumentParser
from pathlib import Path
from threading import Lock


def run(source, digest, out):
    import transfer_qwen
    import qwen_local
    lock = Lock()
    def line(*args, **kwargs):
        with lock:
            print(*args, **kwargs)
    # Override only progress output in this replay process. Reader code, parallelism
    # and seals are unchanged. Neither module normally assigns a global print.
    if any("print" in vars(m) for m in (transfer_qwen, qwen_local)):
        raise ValueError("Unexpected reader logging configuration")
    transfer_qwen.print = qwen_local.print = line
    try:
        transfer_qwen.run(source, digest, out, "replay")
    finally:
        del transfer_qwen.print, qwen_local.print


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--digest", required=True)
    p.add_argument("--out", type=Path, required=True)
    run(**vars(p.parse_args()))
