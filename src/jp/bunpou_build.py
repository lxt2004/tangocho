"""n4_bunpou.txt・n5_bunpou.txt（文法と例文・オリジナル）→ texts/reibun/N4.md・N5.md

  python3 bunpou_build.py

1 項目 = 1 セクション。先頭に意味、続けて例文を 01–113 と同じ JP:/CN: 形式で並べる。
欄の数、重複、ふりがなの付いていない漢字を検査し、1 件でもあれば何も書き出さない。
"""
import os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
KANJI = r"[一-龯々]"
RUBY = re.compile(r"(" + KANJI + r"+)\(([ぁ-ゖー]+)\)")
ruby = lambda s: RUBY.sub(r"<ruby>\1<rt>\2</rt></ruby>", s)

done, bad = {}, []
for lv in ("N4", "N5"):
    name, items, seen = lv.lower() + "_bunpou.txt", [], set()
    for n, l in enumerate(open(os.path.join(here, name), encoding="utf-8"), 1):
        l = l.strip()
        if not l or l.startswith("#"): continue
        c = [x.strip() for x in l.split("|")]
        if len(c) != 6 or not all(c): bad.append(f"{name}:{n}: 欄が {len(c)} 個"); continue
        for x in (c[0], c[2], c[4]):
            if x in seen: bad.append(f"{name}:{n}: 重複 {x}")
            seen.add(x)
        for x in (c[2], c[4]):
            rest = RUBY.sub("", x)
            if re.search(KANJI + r"|[()]", rest): bad.append(f"{name}:{n}: ふりがな漏れ {rest}")
        items.append(c)
    res = [f"# {lv} 文法と例文（{len(items)} 項目・各 2 例文）"]
    for i, c in enumerate(items, 1):
        res += ["", f"## {i:02d} {c[0]}", "", f"CN: {c[1]}<br>"]
        for j, z in ((c[2], c[3]), (c[4], c[5])):
            res += ["", f"JP: {ruby(j)}<br>", f"CN: {z}<br>"]
    done[lv] = (len(items), "\n".join(res) + "\n")
if bad: sys.exit("\n".join(bad))

for lv, (n, t) in done.items():
    out = os.path.join(here, "..", "..", "texts", "reibun", lv + ".md")
    open(out, "w", encoding="utf-8", newline="\n").write(t)
    print(lv, n, "items ->", os.path.normpath(out))