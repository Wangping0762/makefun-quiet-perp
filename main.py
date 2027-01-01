"""Sandbox entrypoint: copy the bind receipt to the output directory.

The grader runs this offline twice and expects byte-identical output, so the
copy is verbatim and nothing else is written.
"""
import os
import shutil
from pathlib import Path


def main() -> None:
    here = Path(__file__).resolve().parent
    source = here / "PREDICTED.json"
    if not source.exists():
        source = Path("/bot/PREDICTED.json")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, out_dir / "PREDICTED.json")
    print("Quiet Perp Momentum bind receipt copied to", out_dir / "PREDICTED.json")


if __name__ == "__main__":
    main()
