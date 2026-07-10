import sys
from pathlib import Path

# Make the src/ modules importable regardless of where this is run from,
# so `python main.py ...` just works from the project root.
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from run_pipeline import main  # noqa: E402

if __name__ == "__main__":
    main()
