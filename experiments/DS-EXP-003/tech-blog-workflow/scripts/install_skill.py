from argparse import ArgumentParser
from datetime import datetime
from pathlib import Path
import shutil
import sys

SKILL_NAME = "tech-blog-workflow"
AGENT_DIRS = {
    "kimi": ".kimi-code/skills",
    "claude": ".claude/skills",
    "codex": ".agents/skills",
}


def paths_overlap(source, target):
    return source == target or source in target.parents or target in source.parents


def backup_path(target):
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    candidate = target.with_name(f"{target.name}.backup-{stamp}")
    counter = 1
    while candidate.exists():
        candidate = target.with_name(f"{target.name}.backup-{stamp}-{counter}")
        counter += 1
    return candidate


def install(source, target, dry_run, force):
    target = target.expanduser().resolve()
    if paths_overlap(source, target):
        raise ValueError("源目录与目标目录不能相同或互相包含")
    print(f"SOURCE: {source}")
    print(f"TARGET: {target}")
    if dry_run:
        print("DRY RUN: 未复制文件")
        return
    backup = None
    if target.exists():
        if not force:
            raise FileExistsError(f"目标已存在，未覆盖：{target}；确认更新时使用 --force，将先备份")
        backup = backup_path(target)
        target.rename(backup)
        print(f"BACKUP: {backup}")
    try:
        shutil.copytree(source, target, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
    except Exception:
        if backup is not None and not target.exists():
            backup.rename(target)
        raise
    print(f"INSTALLED: {target}")


def main():
    parser = ArgumentParser(description="Install the portable tech-blog-workflow skill by copying its complete directory.")
    parser.add_argument("--agent", choices=["kimi", "claude", "codex", "all"], default="kimi")
    parser.add_argument("--scope", choices=["project", "user"], default="project")
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--target", type=Path, help="Exact destination for another Agent Skills compatible tool")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true", help="Back up and replace an existing destination")
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1]

    try:
        if args.target:
            if args.agent != "kimi":
                parser.error("--target cannot be combined with --agent")
            if args.scope != "project":
                parser.error("--target cannot be combined with --scope")
            targets = [args.target]
        else:
            agents = list(AGENT_DIRS) if args.agent == "all" else [args.agent]
            if args.scope == "user":
                targets = [Path.home() / AGENT_DIRS[agent] / SKILL_NAME for agent in agents]
            else:
                repo = args.repo_root.expanduser().resolve()
                targets = [repo / AGENT_DIRS[agent] / SKILL_NAME for agent in agents]
        for target in targets:
            install(source, target, args.dry_run, args.force)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
