# -*- coding: utf-8 -*-
"""扫描 tant-blog 仓库中的 Markdown 笔记，生成静态工作台 workbench.html。

用法（在仓库任意位置执行均可）：
    python tools/build_workbench.py

状态判定规则（正文指去掉标题与代码块后的非空白字符数）：
    empty     front-matter 中 draft: true，或存在 draft: true               -> 未开始
    skeleton  非 draft，正文 < 30 字                                          -> 仅骨架
    short     非 draft，30 <= 正文 < 300 字                                   -> 短篇
    done      非 draft，正文 >= 300 字                                        -> 成稿
"""
from __future__ import annotations

import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = Path(__file__).resolve().parent / "workbench.template.html"
OUTPUT = ROOT / "workbench.html"

EXCLUDE_DIRS = {".git", ".workbuddy", "node_modules", "tools", "public", ".idea", ".vscode"}
EXCLUDE_FILES = {"README.md", "ROADMAP.md", "workbench.md"}


def parse_front_matter(raw: str):
    """解析极简 YAML front-matter，返回 (meta, body)。只处理标量与列表。"""
    meta: dict = {}
    body = raw
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?", raw, re.S)
    if not m:
        return meta, body
    body = raw[m.end():]
    current_key = None
    for line in m.group(1).splitlines():
        kv = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if kv:
            key, val = kv.group(1), kv.group(2).strip()
            if val.startswith("[") and val.endswith("]"):
                meta[key] = [x.strip().strip("\"'") for x in val[1:-1].split(",") if x.strip()]
            elif val == "":
                meta[key] = []
            else:
                meta[key] = val.strip("\"'")
            current_key = key
        elif re.match(r"^\s*-\s+", line) and current_key:
            item = re.sub(r"^\s*-\s+", "", line).strip().strip("\"'")
            if not isinstance(meta.get(current_key), list):
                meta[current_key] = []
            meta[current_key].append(item)
    return meta, body


def count_chars(text: str) -> int:
    return len(re.sub(r"\s", "", text))


def prose_of(body: str) -> str:
    """正文纯文本：去掉代码块、图片语法、标题行与常见 Markdown 标记。"""
    text = re.sub(r"```.*?```", "", body, flags=re.S)
    text = re.sub(r"~~~.*?~~~", "", text, flags=re.S)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"^#{1,6}.*$", "", text, flags=re.M)
    text = re.sub(r"^\s*(```|~~~).*$", "", text, flags=re.M)
    text = re.sub(r"[\s>*`#|~]", "", text)
    text = re.sub(r"\[(.*?)\]\((.*?)\)", r"\1", text)
    return text


def collect_notes():
    notes = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        # 只排除明确列出的目录与隐藏目录
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDE_DIRS and not d.startswith("."))
        for fn in sorted(filenames):
            if not fn.lower().endswith(".md"):
                continue
            full = Path(dirpath) / fn
            rel = full.relative_to(ROOT).as_posix()
            if rel in EXCLUDE_FILES or rel.startswith("tools/"):
                continue
            raw = full.read_text(encoding="utf-8-sig")
            meta, body = parse_front_matter(raw)
            headings = [
                re.sub(r"^#{1,6}\s*", "", line).strip()
                for line in body.splitlines()
                if re.match(r"^#{1,6}\s+\S", line)
            ]
            lines = [l.strip() for l in body.splitlines()]
            non_empty = [l for l in lines if l]
            # 正文（含列表与引用等实质内容）的非空白字符数
            prose_text = re.sub(r"^\s*(#{1,6}\s.*)$", "", body, flags=re.M)
            prose_text = re.sub(r"```.*?```|~~~.*?~~~", "", prose_text, flags=re.S)

            def _plain(s: str) -> str:
                s = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", s)
                s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
                s = re.sub(r"^\s*[-*+]\s+", "", s, flags=re.M)
                s = re.sub(r"^\s*\d+[.、)]\s+", "", s, flags=re.M)
                s = re.sub(r"[\s>*`#|~\-\[\]()]", "", s)
                return s

            prose = len(_plain(prose_text))
            total_chars = count_chars(body)
            draft = str(meta.get("draft", "")).lower() == "true"
            if draft:
                status = "empty"
            elif prose < 30:
                status = "skeleton"
            elif prose < 300:
                status = "short"
            else:
                status = "done"

            parts = rel.split("/")
            category = parts[0] if len(parts) > 1 else "未分类"
            group = parts[1] if len(parts) > 2 else category
            title = meta.get("title") if isinstance(meta.get("title"), str) and meta.get("title") else None
            if not title:
                title = headings[0] if headings else full.stem
            tags = meta.get("tags") if isinstance(meta.get("tags"), list) else []
            notes.append({
                "path": rel,
                "title": title,
                "date": meta.get("date", "") if isinstance(meta.get("date"), str) else "",
                "draft": draft,
                "status": status,
                "prose": prose,
                "chars": total_chars,
                "headings": headings[:16],
                "headingCount": len(headings),
                "tags": tags,
                "category": category,
                "group": group,
            })
    return notes


def git_branch() -> str:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=str(ROOT), stderr=subprocess.DEVNULL
        )
        return out.decode("utf-8", "ignore").strip()
    except Exception:
        return "unknown"


def main() -> int:
    notes = collect_notes()
    # 分类汇总（按目录名前缀排序）
    cats: dict[str, dict] = {}
    for n in notes:
        c = cats.setdefault(n["category"], {
            "key": n["category"], "count": 0, "done": 0, "short": 0,
            "skeleton": 0, "empty": 0, "prose": 0,
        })
        c["count"] += 1
        c[n["status"]] += 1
        c["prose"] += n["prose"]
    categories = sorted(cats.values(), key=lambda x: x["key"])

    counts = {k: sum(1 for n in notes if n["status"] == k) for k in ("done", "short", "skeleton", "empty")}
    data = {
        "generatedAt": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "branch": git_branch(),
        "notes": notes,
        "categories": categories,
        "counts": counts,
        "totalNotes": len(notes),
        "totalProse": sum(n["prose"] for n in notes),
    }

    template = TEMPLATE.read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = template.replace("__DATA_JSON__", payload)
    OUTPUT.write_text(html, encoding="utf-8")

    print(f"OK  {OUTPUT}  ({len(html) / 1024:.1f} KB)")
    print(f"notes={data['totalNotes']}  counts={counts}  prose={data['totalProse']}  branch={data['branch']}")
    for c in categories:
        print(f"  {c['key']}: total={c['count']} done={c['done']} short={c['short']} skeleton={c['skeleton']} empty={c['empty']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
