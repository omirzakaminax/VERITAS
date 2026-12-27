"""Build source and Windows distributions from committed source plus Vite output."""

from pathlib import Path
import subprocess
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]


def files():
    return subprocess.check_output(
        ["git", "ls-tree", "--name-only", "-r", "HEAD"], cwd=root, text=True
    ).splitlines()


for target in ["source", "Windows"]:
    path = root.parent / f"VERITAS-{target}.zip"
    with ZipFile(path, "w", ZIP_DEFLATED) as z:
        for f in files():
            if f.startswith("docs/legacy/"):
                continue
            data = subprocess.check_output(["git", "show", "HEAD:" + f], cwd=root)
            if f.endswith(".cmd"):
                data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            z.writestr("veritas/" + f, data)
        if target == "Windows":
            assert (root / "frontend/dist/index.html").is_file()
            for file in (root / "frontend/dist").rglob("*"):
                if file.is_file():
                    z.write(file, "veritas/" + file.relative_to(root).as_posix())
            for package in (
                "react",
                "react-dom",
                "lucide-react",
                "scheduler",
                "@fontsource-variable/inter",
            ):
                z.write(
                    root / "frontend/node_modules" / package / "LICENSE",
                    "veritas/licenses/" + package.replace("/", "-") + ".txt",
                )
    with ZipFile(path) as z:
        assert z.testzip() is None
        assert not any(
            f.endswith((".env", ".onnx", ".safetensors", ".pyc")) for f in z.namelist()
        )
    print(path, path.stat().st_size)
