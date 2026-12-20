#!/usr/bin/env python3
"""연구단지 단일 진입점. 저장소 루트에서 `python researchcraft/campus.py <명령>`.

명령 목록: python researchcraft/campus.py --help
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine.cli import main  # noqa: E402

if __name__ == '__main__':
    main()
