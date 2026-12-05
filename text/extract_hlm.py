"""Extract 红楼梦逐句精读 text from index.html into markdown/text files.

Usage: python3 extract_hlm.py <repo_dir>

Line types inside each <script type="text/plain" id="chN">:
  # 小节标题
  原文|白话
  ~诗句|白话     (verse)
  -原文|白话     (continuation of previous line, starts with a dash)
  ! 伏笔与深意
"""
import os
import re
import sys

repo = sys.argv[1]
s = open(os.path.join(repo, "index.html"), encoding="utf-8").read()

titles = {
    m.group(1): (m.group(2), m.group(3).replace("\\u3000", "　"))
    for m in re.finditer(r'\{id:"(ch\d+)", n:"([^"]+)", title:"([^"]+)"\}', s)
}
bodies = dict(re.findall(r'<script type="text/plain" id="(ch\d+)">(.*?)</script>', s, re.S))
assert len(bodies) == 120 and len(titles) == 120, (len(bodies), len(titles))

out_dir = os.path.join(repo, "text")
os.makedirs(os.path.join(out_dir, "逐回"), exist_ok=True)

full_orig, full_notes = [], []
stats = {"lines": 0, "notes": 0, "verse": 0}

for k in range(1, 121):
    cid = f"ch{k}"
    n, title = titles[cid]
    head = f"{n}　{title}"
    md = [f"# {head}", ""]
    orig = [head, ""]
    notes = [f"## {head}", ""]
    cur_sec = None
    for raw in bodies[cid].split("\n"):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            cur_sec = line.lstrip("#").strip()
            md += ["", f"## {cur_sec}", ""]
            orig += ["", f"【{cur_sec}】"]
            continue
        if line.startswith("!"):
            note = line[1:].strip()
            md += [f"> 【伏笔与深意】{note}", ""]
            if cur_sec and (not notes or notes[-1] != f"**{cur_sec}**"):
                if f"**{cur_sec}**" not in notes:
                    notes += ["", f"**{cur_sec}**", ""]
            notes.append(f"- {note}")
            stats["notes"] += 1
            continue
        verse = line.startswith("~")
        if verse or line.startswith("-"):
            line = line[1:]
        if "|" in line:
            o, b = line.split("|", 1)
        else:
            o, b = line, ""
        o, b = o.strip(), b.strip()
        if raw.strip().startswith("-"):
            o, b = "——" + o, b if b.startswith("——") else b
        stats["lines"] += 1
        if verse:
            stats["verse"] += 1
            md += [f"　　{o}", f"　　*{b}*", ""]
            orig.append(f"　　{o}")
        else:
            md += [f"{o}", f"　　→ {b}", ""]
            orig.append(o)
    fname = f"{k:03d}.md"
    with open(os.path.join(out_dir, "逐回", fname), "w", encoding="utf-8") as f:
        f.write("\n".join(md).replace("\n\n\n", "\n\n").strip() + "\n")
    full_orig += orig + ["", ""]
    full_notes += notes + [""]

with open(os.path.join(out_dir, "红楼梦原文.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(full_orig).strip() + "\n")
with open(os.path.join(out_dir, "伏笔与深意.md"), "w", encoding="utf-8") as f:
    f.write("# 红楼梦·伏笔与深意（全一百二十回汇编）\n\n" + "\n".join(full_notes).strip() + "\n")

print(stats)
