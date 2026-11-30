#!/usr/bin/env python3
"""Repository launcher for the copy distributed in the DSH Attacker skill."""
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills/dsh-attacker/scripts"))
from dsh_review import main, run_session, trusted_config

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(f"Review setup failed: {exc}")
