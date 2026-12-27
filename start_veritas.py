"""Set up an isolated environment and run the local VERITAS application."""

import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".venv"
PYTHON = ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True)


def main():
    if sys.version_info[:2] not in {(3, 12), (3, 13)} or sys.maxsize < 2**32:
        sys.exit("Please use 64-bit Python 3.12 or 3.13.")
    requirements = ROOT / "backend/requirements.txt"
    if not requirements.is_file():
        sys.exit("Extract the entire VERITAS ZIP before running this launcher.")
    marker = ENV / "veritas-installed"
    version = hashlib.sha256(requirements.read_bytes()).hexdigest()
    if not PYTHON.exists():
        print("Creating a private Python environment...", flush=True)
        venv.create(ENV, with_pip=True)
        marker.unlink(missing_ok=True)
    if not marker.exists() or marker.read_text() != version:
        print("Installing VERITAS dependencies...", flush=True)
        run(PYTHON, "-m", "pip", "install", "-r", requirements)
        marker.write_text(version)
    if not (ROOT / "frontend/dist/index.html").exists():
        npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
        if not npm:
            sys.exit(
                "The source edition requires Node.js 24. Use the Windows ZIP to skip Node.js."
            )
        run(npm, "--prefix", "frontend", "ci")
        run(npm, "--prefix", "frontend", "run", "build")
    for script, filename in [("detector", "model.onnx"), ("vit", "model.safetensors")]:
        if not (ROOT / filename).exists():
            print(
                f"Downloading {filename} from Hugging Face. This may take several minutes...",
                flush=True,
            )
        run(PYTHON, f"backend/{script}.py")
    print(
        "When Uvicorn is running, open http://127.0.0.1:3000 in your browser.",
        flush=True,
    )
    run(
        PYTHON,
        "-m",
        "uvicorn",
        "backend.main:app",
        "--host",
        "127.0.0.1",
        "--port",
        "3000",
    )


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except subprocess.CalledProcessError as exc:
        sys.exit(f"VERITAS stopped during {exc.cmd[1:]}. See the error above.")
