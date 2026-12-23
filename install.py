"""Install only KimFrame in a user-selected agent skill root. No network."""
import argparse
import filecmp
import shutil
import tempfile
from pathlib import Path


def install(root):
    source = Path(__file__).resolve().parent / "skills" / "kimframe"
    for required in ("SKILL.md", "scripts/scene.cpp", "scripts/kimframe.py",
                     "references/direction.md", "references/keeper.json"):
        if not (source / required).is_file():
            raise SystemExit("Incomplete checkout: " + required)
    root = root.expanduser().resolve()
    target = root / "kimframe"
    if root == source or source in root.parents:
        raise SystemExit("Choose a destination outside the source skill")
    if target.exists() or target.is_symlink():
        raise SystemExit(f"Existing destination, no files replaced: {target}")
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        stage = Path(tmp) / "kimframe"
        stage.mkdir()
        for part in ("SKILL.md", "assets", "agents", "references", "scripts"):
            node = source / part
            paths = [node] if node.is_file() else node.rglob("*")
            for path in paths:
                if path.is_symlink():
                    raise SystemExit("Unexpected link: " + path.name)
                if not path.is_file() or path.suffix not in {".md",".py",".cpp",".svg",".json",".yaml"}:
                    continue
                dest = stage / path.relative_to(source)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, dest)
                if not filecmp.cmp(path, dest, shallow=False):
                    raise SystemExit("Copy failed: " + path.name)
        stage.rename(target)
    print(target / "SKILL.md")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path, required=True, help="Parent directory for installed skills")
    install(cli.parse_args().root)
