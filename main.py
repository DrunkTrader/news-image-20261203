"""Write the pre-rendered edition into the make.fun runner's output directory.

The grader reads /output/entry.png. For a local run, set MAKEFUN_OUTPUT_DIR:

    MAKEFUN_OUTPUT_DIR=build/out python main.py
"""

import os
from pathlib import Path
from shutil import copyfile


def write_entry(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    copyfile(Path(__file__).with_name("entry.png"), directory / "entry.png")


if __name__ == "__main__":
    write_entry(Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")))
