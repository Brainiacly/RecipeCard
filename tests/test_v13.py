"""Compatibility entry point for the current V13 integration regression."""
from pathlib import Path
import runpy
if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).with_name("test_v132.py")), run_name="__main__")
