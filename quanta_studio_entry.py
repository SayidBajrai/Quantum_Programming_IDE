"""pip / console entry point for Quanta Studio."""
from __future__ import annotations

import os
import sys


def main() -> None:
    root = os.path.dirname(os.path.abspath(__file__))
    backend = os.path.join(root, "backend")
    if backend not in sys.path:
        sys.path.insert(0, backend)
    os.chdir(backend)
    from app import main as app_main

    app_main()


if __name__ == "__main__":
    main()
