import sys
from pathlib import Path

# The phase2 modules use plain imports (import engine, from kb import ...), as when run with python cli.py.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
