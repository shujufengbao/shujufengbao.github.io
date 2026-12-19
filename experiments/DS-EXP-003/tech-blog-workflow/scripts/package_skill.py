from argparse import ArgumentParser
from datetime import datetime
from pathlib import Path, PurePosixPath
import hashlib
import json
import os
import sys
import zipfile

EXCLUDED_DIRS = {".git", ".venv", "node_modules", ".models", "__pycache__", ".pytest_cache", "local-tests"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".db", ".sqlite", ".sqlite3", ".zip", ".log"}
SECRET_NAMES = {".env", "credentials.json", "token.json", "id_rsa", "id_ed25519"}
SECRET_SUFFIXES = {".pem", ".key", ".p12", ".pfx"}
PRIVATE_MARKERS = (b"PRIVATE " + b"KEY-----", b"BEGIN OPENSSH " + b"PRIVATE KEY")


class PackageError(ValueError):
    pass


def digest(data):
    return hashlib.sha256(data).hexdigest()


def excluded(path, relative):
    if any(part in EXCLUDED_DIRS for part in relative.parts):
        return True
    if path.suffix.lower() in EXCLUDED_SUFFIXES:
        return True
    if path.name == "manifest.json" or path.name == ".DS_Store":
        return True
    return False


def secret_file(path):
    name = path.name.lower()
    return name in SECRET_NAMES or name.startswith(".env.") or path.suffix.lower() in SECRET_SUFFIXES


def collect_files(source):
    records = []
    for path in sorted(source.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(source)
        if excluded(path, relative):
            continue
        if path.is_symlink():
            raise PackageError(f"分享包不允许符号链接：{relative}")
        if secret_file(path):
            raise PackageError(f"检测到可能的秘密文件，已停止打包：{relative}")
        data = path.read_bytes()
        if any(marker in data for marker in PRIVATE_MARKERS):
            raise PackageError(f"检测到私钥内容，已停止打包：{relative}")
        records.append((relative, data))
    if not records:
        raise PackageError("没有可打包文件")
    return records


def metadata_for(source):
    try:
        metadata = json.loads((source / "skill.json").read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise PackageError(f"无法读取 skill.json：{exc}")
    if metadata.get("name") != source.name or metadata.get("entry") != "SKILL.md" or not metadata.get("version"):
        raise PackageError("skill.json 的名称、入口或版本与目录不符")
    return metadata


def zip_info(name):
    info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    return info


def build_package(source, output, dry_run, force):
    metadata = metadata_for(source)
    records = collect_files(source)
    manifest = {
        "format_version": 1,
        "skill": metadata["name"],
        "version": metadata["version"],
        "entry": metadata["entry"],
        "files": [
            {"path": relative.as_posix(), "size": len(data), "sha256": digest(data)}
            for relative, data in records
        ],
    }
    manifest_data = (json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    output = output.expanduser().resolve()
    checksum_path = Path(str(output) + ".sha256")
    print(f"SOURCE: {source}")
    print(f"OUTPUT: {output}")
    print(f"FILES: {len(records)}")
    print(f"UNCOMPRESSED BYTES: {sum(len(data) for _, data in records)}")
    if dry_run:
        print("DRY RUN: 未创建 ZIP 或校验和文件")
        return
    for path in (output, checksum_path):
        if path.exists() and not force:
            raise PackageError(f"目标已存在，未覆盖：{path}；确认替换时使用 --force")
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(output.name + f".tmp-{os.getpid()}")
    try:
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for relative, data in records:
                archive.writestr(zip_info(f"{source.name}/{relative.as_posix()}"), data)
            archive.writestr(zip_info(f"{source.name}/manifest.json"), manifest_data)
        os.replace(temporary, output)
    finally:
        if temporary.exists():
            temporary.unlink()
    zip_digest = digest(output.read_bytes())
    checksum_path.write_text(f"{zip_digest}  {output.name}\n", encoding="ascii")
    verify_package(output)
    print(f"PACKAGE OK: {output}")
    print(f"SHA256: {zip_digest}")
    print(f"CHECKSUM FILE: {checksum_path}")


def verify_package(package):
    package = package.expanduser().resolve()
    if not package.is_file():
        raise PackageError(f"ZIP 不存在：{package}")
    with zipfile.ZipFile(package) as archive:
        corrupt = archive.testzip()
        if corrupt:
            raise PackageError(f"ZIP CRC 校验失败：{corrupt}")
        names = archive.namelist()
        for name in names:
            pure = PurePosixPath(name)
            if pure.is_absolute() or ".." in pure.parts or "\\" in name:
                raise PackageError(f"ZIP 包含危险路径：{name}")
        manifests = [name for name in names if name.count("/") == 1 and name.endswith("/manifest.json")]
        if len(manifests) != 1:
            raise PackageError("ZIP 必须且只能包含一个根技能目录下的 manifest.json")
        manifest_name = manifests[0]
        root = manifest_name.split("/", 1)[0]
        manifest = json.loads(archive.read(manifest_name).decode("utf-8"))
        if manifest.get("format_version") != 1 or manifest.get("skill") != root:
            raise PackageError("manifest 格式或技能名不符")
        expected = {f"{root}/manifest.json"}
        for record in manifest.get("files", []):
            relative = record.get("path", "")
            pure = PurePosixPath(relative)
            if not relative or pure.is_absolute() or ".." in pure.parts or "\\" in relative:
                raise PackageError(f"manifest 包含危险文件路径：{relative}")
            name = f"{root}/{relative}"
            expected.add(name)
            if name not in names:
                raise PackageError(f"ZIP 缺少文件：{name}")
            data = archive.read(name)
            if len(data) != record.get("size") or digest(data) != record.get("sha256"):
                raise PackageError(f"文件哈希或大小不符：{name}")
        if set(names) != expected:
            extras = sorted(set(names) - expected)
            raise PackageError(f"ZIP 包含 manifest 未登记的文件：{extras}")
        metadata = json.loads(archive.read(f"{root}/skill.json").decode("utf-8"))
        if metadata.get("name") != manifest.get("skill") or metadata.get("version") != manifest.get("version"):
            raise PackageError("skill.json 与 manifest 的名称或版本不一致")
    return manifest


def main():
    parser = ArgumentParser(description="Package and verify tech-blog-workflow with per-file SHA-256 manifests.")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--verify", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    if args.verify and (args.output or args.dry_run or args.force):
        parser.error("--verify cannot be combined with --output, --dry-run or --force")
    source = Path(__file__).resolve().parents[1]
    try:
        if args.verify:
            manifest = verify_package(args.verify)
            package = args.verify.expanduser().resolve()
            print(f"VERIFY OK: {package}")
            print(f"SKILL: {manifest['skill']} {manifest['version']}")
            print(f"FILES: {len(manifest['files'])}")
            print(f"SHA256: {digest(package.read_bytes())}")
        else:
            output = args.output if args.output else source.parent / f"{source.name}-share.zip"
            build_package(source, output, args.dry_run, args.force)
    except (OSError, zipfile.BadZipFile, json.JSONDecodeError, PackageError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
