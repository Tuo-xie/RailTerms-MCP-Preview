"""Preserve the upstream scripts byte-for-byte; explicit command only, no default integration."""
from pathlib import Path
import runpy
import sys
from .manifest import verify

def _launch(name: str) -> None:
    payload = Path(__file__).resolve().parent / "payload"
    try:
        verify(payload)
    except (OSError, ValueError) as exc:
        print(f"Education resources rejected: {exc}", file=sys.stderr)
        raise SystemExit(2)
    # The unmodified candidate imports card_demo from its own directory and
    # checks its path and hash. In this fresh CLI process, keep that contract.
    sys.path.insert(0, str(payload))
    sys.dont_write_bytecode = True
    runpy.run_path(str(payload / name), run_name="__main__")

def cards() -> None:
    _launch("card_demo.py")

def candidates() -> None:
    _launch("candidate_navigation.py")
