#!/usr/bin/env python3
"""Run CFC ID generator from project root (works from any cwd)."""
import os
import sys

# Change to script directory so relative paths (Template.pdf, assets/) work
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.getcwd())

from main import main

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import traceback
        print("Error:", e, file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)
