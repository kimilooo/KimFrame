"""Install only KimFrame in a user-selected agent skill root. No network."""
import argparse
import filecmp
import os
import shutil
import tempfile
from pathlib import Path


def agent_root(agent, project=None):
    """Known local skill roots only; no account registration or config edits."""
    home = Path.home()
    if agent == "codex":
        return Path(os.environ.get("CODEX_HOME") or home / ".codex") / "skills"
    if agent == "gemini":
        return home / ".gemini" / "skills"
    if agent == "claude":
        return home / ".claude" / "skills"
    if agent == "project":
        if project is None or not project.is_dir():
            raise SystemExit("Provide an existing project directory with --project")
        return project / ".agents" / "skills"
    raise SystemExit("Unknown host; use --root for a verified custom directory")


def install(root, update_backup=None):
    source = Path(__file__).resolve().parent / "skills" / "kimframe"
    for required in ("SKILL.md", "scripts/scene.cpp", "scripts/kimframe.py", "scripts/intake.py", "references/interview.md", "references/hosts.md",
                     "scripts/studio.py", "references/studio.md", "references/direction.md", "references/keeper.json"):
        if not (source / required).is_file():
            raise SystemExit("Incomplete checkout: " + required)
    root = root.expanduser().resolve()
    target = root / "kimframe"
    if root == source or source in root.parents:
        raise SystemExit("Choose a destination outside the source skill")
    if target.is_symlink() or (target.exists() and update_backup is None):
        raise SystemExit(f"Existing destination, no files replaced: {target}")
    if update_backup is not None:
        if not target.is_dir() or not (target / "SKILL.md").is_file():
            raise SystemExit("No existing KimFrame installation. Use the normal install command.")
        if "name: kimframe" not in (target / "SKILL.md").read_text(encoding="utf-8").splitlines()[:5]:
            raise SystemExit("Unrecognized installation. No files replaced.")
        if target == source or target in source.parents or (target / ".git").exists():
            raise SystemExit("A checkout must be updated through version control.")
        backup = update_backup.expanduser()
        if backup.exists() or backup.is_symlink():
            raise SystemExit("Choose a fresh backup path.")
        backup = backup.resolve()
        if root in backup.parents or source in backup.parents or not backup.parent.is_dir():
            raise SystemExit("Choose a backup outside the installation under an existing directory.")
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
        if update_backup is not None:
            target.rename(backup)
        try:
            stage.rename(target)
        except BaseException:
            if update_backup is not None and not target.exists():
                backup.rename(target)
            raise
    if update_backup is not None:
        print(f"Previous copy saved at {backup}")
    print(target / "SKILL.md")
    print("Refresh your agent. Ask it to use KimFrame for a new idea; expect ten questions before design.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group(required=True)
    group.add_argument("--root", type=Path, help="Parent directory for installed skills")
    group.add_argument("--agent", choices=("codex", "gemini", "claude", "project"), help="Known local skill directory")
    cli.add_argument("--project", type=Path, help="Existing workspace for --agent project")
    cli.add_argument("--update-backup", type=Path, help="Move the old copy here before installing")
    args = cli.parse_args()
    if args.project is not None and args.agent != "project":
        cli.error("--project requires --agent project")
    install(args.root if args.root is not None else agent_root(args.agent, args.project), args.update_backup)
