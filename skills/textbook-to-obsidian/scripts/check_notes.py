"""Read-only checks for Obsidian notes. Python 3.10+, no dependencies."""
import argparse
from collections import defaultdict
from pathlib import Path
import re
import sys
import unicodedata


def key(value):
    return unicodedata.normalize("NFC", str(value).replace("\\", "/")).casefold()


def without_code(text):
    fence = ""
    for line in text.splitlines():
        if fence:
            if re.fullmatch(re.escape(fence[0]) + "{%d,}" % len(fence), line.strip()):
                fence = ""
        elif match := re.match(r"^\s*([~]{3,}|[\x60]{3,})", line):
            fence = match[1]
        else:
            yield re.sub(r"(\x60+).*?\1", "", line)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("scope", nargs="*", help="Files or folders relative to the vault")
    parser.add_argument("--sources", action="store_true", help="Require a source comment")
    parser.add_argument("--chain", help="Start note path relative to the vault, including .md")
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        parser.error("找不到笔记库")

    index = defaultdict(set)
    full_paths = defaultdict(set)
    notes = set()
    for file in root.rglob("*"):
        rel = file.relative_to(root)
        if any(p.startswith(".") for p in rel.parts) or file.is_symlink() or not file.is_file():
            continue
        if not file.resolve().is_relative_to(root):
            continue
        variants = [rel]
        if file.suffix.lower() == ".md":
            notes.add(file)
            variants.append(rel.with_suffix(""))
        for variant in variants:
            full_paths[key(variant)].add(file)
            for i in range(len(variant.parts)):
                index[key(Path(*variant.parts[i:]))].add(file)

    selected = set()
    for scope in args.scope or ["."]:
        folder = (root / scope).resolve()
        group = {f for f in notes if f.is_relative_to(folder)}
        if not folder.is_relative_to(root) or not group:
            parser.error(f"范围不在库中或没有 Markdown 笔记：{scope}")
        selected.update(group)

    problems = []
    next_note = {}
    links = 0
    for file in sorted(selected):
        rel = file.relative_to(root)
        try:
            body = "\n".join(without_code(file.read_text(encoding="utf-8-sig")))
        except (OSError, UnicodeError) as error:
            problems.append(f"{rel} 读取失败 {error}")
            continue
        if args.sources and not re.search(r"%%\s*来源[：:]\s*[^\s%][^%]*%%", body):
            problems.append(f"{rel} 缺少来源")
        body = re.sub(r"%%.*?%%|<!--.*?-->", "", body, flags=re.S)
        for match in re.finditer(r"(?<!\\)\[\[([^\]\n]+)\]\]", body):
            target = match[1].split("|")[0].split("#")[0].strip().replace("\\", "/")
            if not target or re.match(r"^\w+://", target):
                continue
            links += 1
            candidates = index.get(key(target), set())
            if target.startswith(("./", "../")):
                exact = (file.parent / target).resolve()
                candidates = (full_paths.get(key(exact.relative_to(root)), set())
                              if exact.is_relative_to(root) else set())
            elif target.startswith("/"):
                candidates = full_paths.get(key(target.lstrip("/")), set())
            elif "/" in target:
                candidates = full_paths.get(key(target), candidates)
            if len(candidates) != 1:
                reason = "同名歧义" if candidates else "目标缺失"
                problems.append(f"{rel} {reason} {match[0]}")
                continue
            if args.chain and re.search(r"下一节\s*[：:]\s*$", body[max(0, match.start()-24):match.start()]):
                if file in next_note:
                    problems.append(f"{rel} 有多条下一节导航")
                next_note[file] = next(iter(candidates))

    if args.chain:
        current = (root / args.chain).resolve()
        if current not in selected:
            parser.error("导航起点须在检查范围内")
        seen = set()
        while current in selected:
            if current in seen:
                problems.append(f"下一节循环 {current.relative_to(root)}")
                break
            seen.add(current)
            current = next_note.get(current)
        for file in sorted(selected - seen):
            problems.append(f"导航未覆盖 {file.relative_to(root)}")

    for problem in problems:
        print(problem)
    print(f"检查 {len(selected)} 篇笔记，{links} 处链接或嵌入，发现 {len(problems)} 个问题。")
    return int(bool(problems))


if __name__ == "__main__":
    sys.exit(main())
