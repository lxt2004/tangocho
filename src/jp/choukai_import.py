"""聴解の対訳 Markdown を texts/choukai/ に取り込む。

  python3 choukai_import.py <元のフォルダ>

元のフォルダの下に N1_聴解/ N2_聴解/ N3_聴解/ があり、
「2024年7月_N2聴解_假名中文对照.md」という名前で並んでいる前提。
URL に日本語を入れないよう texts/choukai/N2/2024-07.md に置き直す。
一覧は build.sh がこのフォルダを見て作るので、取り込んだあとは build.sh を実行する。
"""
import os, re, sys, glob

src = sys.argv[1] if len(sys.argv) > 1 else "."
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "texts", "choukai")
n = 0
for f in sorted(glob.glob(os.path.join(src, "N*_聴解", "*.md"))):
    m = re.match(r"(\d{4})年(\d{1,2})月_(N\d)聴解_", os.path.basename(f))
    if not m:
        print("skip:", f); continue
    y, mo, lv = m.groups()
    d = os.path.join(out, lv); os.makedirs(d, exist_ok=True)
    t = open(f, encoding="utf-8").read().replace("\r\n", "\n")
    open(os.path.join(d, f"{y}-{int(mo):02d}.md"), "w", encoding="utf-8", newline="\n").write(t)
    n += 1
print(n, "files ->", os.path.normpath(out))
