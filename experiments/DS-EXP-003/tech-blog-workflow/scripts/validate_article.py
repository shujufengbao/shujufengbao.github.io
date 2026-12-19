from argparse import ArgumentParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import re
import sys

try:
    from PIL import Image
except ImportError:
    Image = None

LINK_PATTERN = re.compile(r"(!?)\[[^\]]*\]\(([^)]+)\)")
H1_PATTERN = re.compile(r"^#\s+\S")
PLACEHOLDER_PATTERN = re.compile(r"TODO|TBD|待补充|example\.com|YOUR_(?:API_)?KEY|\{\{[^{}]+\}\}", re.IGNORECASE)
SCHEMES_TO_IGNORE = {"http", "https", "mailto", "tel", "data", "ftp"}


def destination(raw):
    raw = raw.strip()
    if raw.startswith("<") and ">" in raw:
        return raw[1:raw.index(">")]
    return raw.split()[0] if raw else raw


def content_lines(text):
    in_fence = False
    marker = None
    for line in text.splitlines():
        stripped = line.lstrip()
        current = stripped[:3]
        if current in ("```", "~~~"):
            if not in_fence:
                in_fence = True
                marker = current
            elif current == marker:
                in_fence = False
                marker = None
            continue
        if not in_fence:
            yield line


def check_fences(text):
    in_fence = False
    marker = None
    for line in text.splitlines():
        current = line.lstrip()[:3]
        if current not in ("```", "~~~"):
            continue
        if not in_fence:
            in_fence = True
            marker = current
        elif current == marker:
            in_fence = False
            marker = None
    return in_fence


def local_target(article, target):
    target = unquote(target)
    if re.match(r"^[A-Za-z]:[\\/]", target) or target.startswith("\\\\"):
        return Path(target)
    parts = urlsplit(target)
    if parts.scheme.lower() in SCHEMES_TO_IGNORE or target.startswith(("#", "//")):
        return None
    path = parts.path
    if not path:
        return None
    candidate = Path(path)
    if not candidate.is_absolute():
        candidate = article.parent / candidate
    return candidate


def main():
    parser = ArgumentParser(description="Validate a Markdown article and its local assets.")
    parser.add_argument("article", type=Path)
    parser.add_argument("--width", type=int)
    parser.add_argument("--height", type=int)
    args = parser.parse_args()
    if bool(args.width) != bool(args.height):
        parser.error("--width and --height must be supplied together")

    article = args.article.expanduser().resolve()
    errors = []
    warnings = []
    external = set()
    image_count = 0

    if not article.is_file():
        print(f"ERROR: 文件不存在：{article}")
        return 1
    try:
        text = article.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        print(f"ERROR: 不是有效 UTF-8 文本：{exc}")
        return 1

    visible = list(content_lines(text))
    h1_count = sum(bool(H1_PATTERN.match(line)) for line in visible)
    if h1_count != 1:
        errors.append(f"应有且仅有一个 H1，实际为 {h1_count}")
    if check_fences(text):
        errors.append("存在未闭合的代码围栏")
    if "摘要" not in text:
        warnings.append("未找到摘要")
    if "关键词" not in text:
        warnings.append("未找到关键词")
    if "参考资料" not in text and "参考来源" not in text:
        warnings.append("未找到参考资料或参考来源章节")
    placeholders = sorted(set(PLACEHOLDER_PATTERN.findall(text)))
    if placeholders:
        warnings.append("发现可能的占位符：" + "、".join(placeholders))
    if Image is None:
        warnings.append("未安装 Pillow，无法验证图片完整性和像素尺寸")

    for match in LINK_PATTERN.finditer(text):
        is_image = match.group(1) == "!"
        target = destination(match.group(2))
        parts = urlsplit(target)
        if parts.scheme.lower() in ("http", "https") or target.startswith("//"):
            external.add(target)
            continue
        candidate = local_target(article, target)
        if candidate is None:
            continue
        if not candidate.is_file():
            errors.append(f"本地链接不存在：{target}")
            continue
        if not is_image:
            continue
        image_count += 1
        if Image is None:
            continue
        try:
            with Image.open(candidate) as image:
                size = image.size
                image.verify()
            if args.width and size != (args.width, args.height):
                errors.append(f"图片尺寸不符：{target}，实际 {size[0]}×{size[1]}，期望 {args.width}×{args.height}")
            else:
                print(f"IMAGE OK: {target} ({size[0]}×{size[1]})")
        except Exception as exc:
            errors.append(f"图片无法读取或校验：{target}：{exc}")

    if image_count == 0:
        warnings.append("未找到本地图片引用；纯文本文章可忽略此警告")

    for message in errors:
        print(f"ERROR: {message}")
    for message in warnings:
        print(f"WARN: {message}")
    if external:
        print("外部链接（脚本未请求网络，需用浏览器核对内容）：")
        for url in sorted(external):
            print(f"  {url}")
    print(f"SUMMARY: {len(errors)} error(s), {len(warnings)} warning(s), {image_count} local image(s), {len(external)} external link(s)")
    if not errors:
        print("PASS: 静态结构、图片和本地链接检查通过；事实、代码场景与图像画面仍需分别验证")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
