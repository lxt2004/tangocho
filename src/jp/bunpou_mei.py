"""n1〜n3_bunpou_mei.txt（文法名と意味）を texts/reibun/N1〜N3.md の見出しに付ける

  python3 bunpou_mei.py

見出し「## 01」を「## 01 文法名」にし、その下に意味を CN: で 1 行入れる。例文と会話は変えない。
何度実行しても同じ結果になる。reibun_import.py で作り直したあとも実行する。
"""
import os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
out, bad = [], []
for lv in ("N1", "N2", "N3"):
    ls = [l.strip() for l in open(os.path.join(here, lv.lower() + "_bunpou_mei.txt"), encoding="utf-8")]
    mei = [l.split("|") for l in ls if l and not l.startswith("#")]
    p = os.path.normpath(os.path.join(here, "..", "..", "texts", "reibun", lv + ".md"))
    src = open(p, encoding="utf-8").read()
    # 見出しと、見出し直後（JP: より前）の意味の行をまとめて置き換える
    HEAD = re.compile(r"^## (\d+)[^\n]*\n(?:\nCN: [^\n]*\n)?", re.M)
    nums = [int(n) for n in HEAD.findall(src)]
    if nums != list(range(1, len(mei) + 1)): bad.append(f"{lv}: 組 {len(nums)} と文法名 {len(mei)} が合わない")
    if any(len(m) != 2 or not all(m) for m in mei): bad.append(f"{lv}: 「文法|意味」になっていない行がある")
    if len({m[0] for m in mei}) != len(mei): bad.append(f"{lv}: 文法名が重複")
    if bad: continue
    out.append((p, HEAD.sub(lambda m: "## {} {}\n\nCN: {}<br>\n".format(m[1], *mei[int(m[1]) - 1]), src)))
if bad: sys.exit("\n".join(bad))
for p, t in out:
    open(p, "w", encoding="utf-8", newline="\n").write(t)
    print(p)
