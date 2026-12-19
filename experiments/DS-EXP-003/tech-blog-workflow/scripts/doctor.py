from argparse import ArgumentParser
from importlib.util import find_spec
from pathlib import Path
import json
import os
import re
import sys

REQUIRED_FILES = [
    "SKILL.md",
    "README.md",
    "CHANGELOG.md",
    "skill.json",
    "agents/openai.yaml",
    "assets/article-template.md",
    "assets/completion-record-template.md",
    "assets/discovery-template.md",
    "assets/project-config.example.json",
    "assets/source-matrix-template.md",
    "assets/experiment-report-template.md",
    "assets/validation-report-template.md",
    "references/agent-adaptation.md",
    "references/creation.md",
    "references/discovery.md",
    "references/source-verification.md",
    "references/experiment-design.md",
    "references/publishing.md",
    "scripts/install_skill.py",
    "scripts/validate_article.py",
    "scripts/doctor.py",
    "scripts/package_skill.py",
]


def main():
    parser = ArgumentParser(description="Check the tech-blog-workflow skill and local project prerequisites.")
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--article-dir", default="文章")
    parser.add_argument("--topic-library", type=Path)
    parser.add_argument("--json", action="store_true", dest="json_output")
    args = parser.parse_args()
    skill = Path(__file__).resolve().parents[1]
    repo = args.repo_root.expanduser().resolve()
    article_dir = Path(args.article_dir).expanduser()
    if not article_dir.is_absolute():
        article_dir = repo / article_dir
    topic_library = args.topic_library.expanduser() if args.topic_library else article_dir / "选题库.md"
    if not topic_library.is_absolute():
        topic_library = repo / topic_library

    errors = []
    warnings = []
    info = []
    if sys.version_info < (3, 8):
        errors.append("需要 Python 3.8 或更高版本")
    else:
        info.append(f"Python {sys.version.split()[0]}")
    if find_spec("PIL") is None:
        warnings.append("未安装 Pillow：静态结构检查可运行，图片完整性和尺寸检查不可用")
    else:
        info.append("Pillow 可用：可检查图片完整性和尺寸")

    for relative in REQUIRED_FILES:
        if not (skill / relative).is_file():
            errors.append(f"技能文件缺失：{relative}")
    try:
        metadata = json.loads((skill / "skill.json").read_text(encoding="utf-8"))
        if metadata.get("name") != "tech-blog-workflow":
            errors.append("skill.json 中的技能名不正确")
        if not metadata.get("version") or metadata.get("entry") != "SKILL.md":
            errors.append("skill.json 缺少版本或正确入口")
        info.append(f"技能版本 {metadata.get('version', '未知')}")
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        errors.append(f"skill.json 无法读取：{exc}")
    try:
        text = (skill / "SKILL.md").read_text(encoding="utf-8")
        if not text.startswith("---\nname: tech-blog-workflow\ndescription: "):
            errors.append("SKILL.md frontmatter 缺少正确的 name 或 description")
        for relative in sorted(set(re.findall(r"`((?:references|assets|scripts|agents)/[^`]+)`", text))):
            if not (skill / relative).is_file():
                errors.append(f"SKILL.md 引用不存在：{relative}")
    except (OSError, UnicodeDecodeError) as exc:
        errors.append(f"SKILL.md 无法读取：{exc}")
    try:
        json.loads((skill / "assets/project-config.example.json").read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        errors.append(f"项目配置示例无法读取：{exc}")

    if not article_dir.is_dir():
        warnings.append(f"文章目录不存在：{article_dir}")
    elif not os.access(article_dir, os.W_OK):
        errors.append(f"文章目录不可写：{article_dir}")
    else:
        info.append(f"文章目录可用：{article_dir}")
    if topic_library.is_file():
        info.append(f"选题库可用：{topic_library}")
    else:
        warnings.append(f"未找到选题库，完成记录需用户指定或另行确认：{topic_library}")

    manual = [
        "浏览器／搜索：需由当前智能体确认，doctor 不伪造联网结果",
        "代码执行：需使用目标项目标准命令验收",
        "图像视觉检查：需由多模态工具逐张确认",
        "外部发布与 Git 推送：默认关闭，需用户明确授权",
    ]
    report = {
        "skill_root": str(skill),
        "repo_root": str(repo),
        "errors": errors,
        "warnings": warnings,
        "info": info,
        "manual_checks": manual,
    }
    if args.json_output:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for message in info:
            print(f"INFO: {message}")
        for message in warnings:
            print(f"WARN: {message}")
        for message in errors:
            print(f"ERROR: {message}")
        for message in manual:
            print(f"MANUAL: {message}")
        print(f"SUMMARY: {len(errors)} error(s), {len(warnings)} warning(s)")
        if not errors:
            print("PASS: 技能结构和本地前置条件可用；仍需完成人工能力检查")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
