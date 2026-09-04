# Optional entrypoint for CLI or orchestration
# Equivalent to: python -m streamlit run app/ui/streamlit_app.py
# Run: python run.py  (from project root)

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ENTRYPOINT = ROOT / "app" / "ui" / "streamlit_app.py"


def main() -> int:
    if not ENTRYPOINT.exists():
        print(f"[run.py] Entrypoint missing: {ENTRYPOINT}", file=sys.stderr)
        return 1

    env = os.environ.copy()
    # Make `from app.core.x import y` work without installing the package.
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = str(ROOT) + (os.pathsep + existing if existing else "")

    # Sensible local defaults; overridable via env.
    env.setdefault("STREAMLIT_SERVER_PORT", "8501")
    env.setdefault("STREAMLIT_SERVER_ADDRESS", "127.0.0.1")
    env.setdefault("STREAMLIT_BROWSER_GATHER_USAGE_STATS", "false")

    cmd = [sys.executable, "-m", "streamlit", "run", str(ENTRYPOINT)]
    print(f"[run.py] launching: {' '.join(cmd)}")
    print(f"[run.py] open http://{env['STREAMLIT_SERVER_ADDRESS']}:{env['STREAMLIT_SERVER_PORT']}")

    try:
        return subprocess.call(cmd, env=env, cwd=str(ROOT))
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    import subprocess
    raise SystemExit(main())