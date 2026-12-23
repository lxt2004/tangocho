"""n4_bunpou.txt・n5_bunpou.txt（文法と例文・オリジナル）→ texts/reibun/N4.md・N5.md

  python3 bunpou_build.py

「■文法|意味」の下に「例文|訳」を 1 行ずつ、いくつでも（2 つ以上）。1 項目 = 1 セクション。
項目数、欄の数、重複、ふりがなの付いていない漢字を検査し、1 件でもあれば何も書き出さない。
"""
import os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
KANJI = r"[一-龯々]"
RUBY = re.compile(r"(" + KANJI + r"+)\(([ぁ-ゖー]+)\)")
ruby = lambda s: RUBY.sub(r"<ruby>\1<rt>\2</rt></ruby>", s)

done, bad = {}, []
for lv, want in (("N4", 120), ("N5", 119)):          # 再生リストの本数
    name, items, seen = lv.lower() + "_bunpou.txt", [], set()
    for n, l in enumerate(open(os.path.join(here, name), encoding="utf-8"), 1):
        l = l.strip()
        if not l or l.startswith("#"): continue
        head = l.startswith("■")
        c = [x.strip() for x in l.lstrip("■").split("|")]
        if len(c) != 2 or not all(c): bad.append(f"{name}:{n}: 欄が {len(c)} 個"); continue
        if c[0] in seen: bad.append(f"{name}:{n}: 重複 {c[0]}")
        seen.add(c[0])
        if head: items.append((c, [])); continue
        if not items: bad.append(f"{name}:{n}: 項目より前に例文がある"); continue
        rest = RUBY.sub("", c[0])
        if re.search(KANJI + r"|[()]", rest): bad.append(f"{name}:{n}: ふりがな漏れ {rest}")
        items[-1][1].append(c)
    if len(items) != want: bad.append(f"{name}: {len(items)} 項目（{want} のはず）")
    bad += [f"{name}: 例文が 2 つ未満 {t}" for (t, _), ex in items if len(ex) < 2]
    total = sum(len(ex) for _, ex in items)
    res = [f"# {lv} 文法と例文（{len(items)} 項目・{total} 例文）"]
    for i, ((t, m), ex) in enumerate(items, 1):
        res += ["", f"## {i:02d} {t}", "", f"CN: {m}<br>"]
        for j, z in ex:
            res += ["", f"JP: {ruby(j)}<br>", f"CN: {z}<br>"]
    done[lv] = (len(items), total, "\n".join(res) + "\n")
if bad: sys.exit("\n".join(bad))

for lv, (n, total, t) in done.items():
    out = os.path.join(here, "..", "..", "texts", "reibun", lv + ".md")
    open(out, "w", encoding="utf-8", newline="\n").write(t)
    print(lv, n, "items,", total, "examples ->", os.path.normpath(out))