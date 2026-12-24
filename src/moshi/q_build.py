"""q/N?_a.txt・N?_b.txt（文法模試の問題・オリジナル）を検査し、wwwroot/data/N?.json を作る

  python3 q_build.py N3_a      そのファイルだけ検査する（何も書き出さない）
  python3 q_build.py           全部を検査し、1 件も誤りがなければ JSON を書き出す

書式（1 項目 = 空所補充 1 問 + 並べ替え 1 問）。漢字(かな) がふりがな。中国語は簡体字
  @11
  Q 忙(いそが)しい母(はは)の【】、私(わたし)が晩(ばん)ご飯(はん)を作(つく)りました。
  A かわりに
  X おかげで|「おかげで」表示因为……而有好结果，与此句不符
  X ……（X は 3 行。| の後ろは、その選択肢が違う理由）
  T 我代替忙碌的妈妈做了晚饭。
  W 「名词＋の＋かわりに」表示代替……
  S 前の部分/一/二/三/四/後の部分        正しい順。前・後は空でもよい
  T 並べ替えの訳
  W 並べ替えの解説
"""
import json, os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.normpath(os.path.join(here, "..", ".."))
KANJI = r"[一-龯々〆ヶ]"
RUBY = re.compile(r"(" + KANJI + r"+)\(([ぁ-ゖー]+)\)")
plain = lambda s: RUBY.sub(r"\1", s)
norm = lambda s: re.sub(r"[\s、。？！「」『』…・,.?!/【】]", "", plain(s))
PARTS = [(lv, p) for lv in ("N5", "N4", "N3", "N2", "N1") for p in "ab"]

def grammar(lv):
    """対訳の texts/reibun/N?.md から、番号 → (文法名, 意味, 例文)"""
    src = open(os.path.join(root, "texts", "reibun", lv + ".md"), encoding="utf-8").read()
    out = {}
    for m in re.finditer(r"^## (\d+) ([^\n]+)\n\nCN: ([^\n]*?)<br>\n(.*?)(?=^## |\Z)", src, re.S | re.M):
        body = re.sub(r"<rt>.*?</rt>|</?ruby>|<br>|\*\*", "", m[4])
        out[int(m[1])] = (m[2], m[3], [l[4:] for l in body.split("\n") if l.startswith("JP: ")])
    return out

def check(lv, part, gram):
    name = f"{lv}_{part}.txt"
    bad, items, cur = [], {}, None
    want = range(1, 61) if part == "a" else range(61, len(gram) + 1)
    path = os.path.join(here, "q", name)
    if not os.path.exists(path): return [f"{name}: ファイルがない"], {}
    olds = [norm(j) for g in gram.values() for j in g[2]]
    for n, l in enumerate(open(path, encoding="utf-8"), 1):
        l = l.strip()
        if not l or l.startswith("#"): continue
        if l.startswith("@"):
            no = int(l[1:].split()[0])
            if no in items: bad.append(f"{name}:{n}: @{no} が重複")
            cur = items[no] = {"n": n, "seq": "", "v": []}; continue
        k, _, v = l.partition(" ")
        if cur is None or k not in "QAXTWS" or len(k) != 1 or not v.strip(): bad.append(f"{name}:{n}: 行の形が違う {l[:30]}"); continue
        cur["seq"] += k; cur["v"].append(v.strip())
    for no in want:
        if no not in items: bad.append(f"{name}: @{no} がない")
    out = {}
    for no, it in items.items():
        at = f"{name}:{it['n']}: @{no}"
        if no not in want: bad.append(f"{at} は範囲外")
        if it["seq"] != "QAXXXTWSTW": bad.append(f"{at} 行の順が {it['seq']}（QAXXXTWSTW のはず）"); continue
        q, a, *xs, t1, w1, s, t2, w2 = it["v"]
        if q.count("【】") != 1: bad.append(f"{at} Q に【】が 1 つない")
        xs = [x.split("|") for x in xs]
        if any(len(x) != 2 or not all(y.strip() for y in x) for x in xs): bad.append(f"{at} X は「選択肢|理由」"); continue
        xs = [[y.strip() for y in x] for x in xs]
        if len({norm(c) for c in [a] + [x[0] for x in xs]}) != 4: bad.append(f"{at} 選択肢が重複")
        sp = [x.strip() for x in s.split("/")]
        if len(sp) != 6 or not all(sp[1:5]): bad.append(f"{at} S は / 区切りで 6 つ（中の 4 つは空にしない）"); continue
        if len({norm(x) for x in sp[1:5]}) != 4: bad.append(f"{at} S に同じ部品がある")
        for f in [q, a, s] + [x[0] for x in xs]:
            r = RUBY.sub("", f)
            if re.search(KANJI + r"|[()（）]", r): bad.append(f"{at} ふりがな漏れか括弧 {r[:40]}")
        for f in (q.replace("【】", a), "".join(sp)):
            f = norm(f)
            for o in olds:
                if f == o or any(f[i:i + 16] in o for i in range(len(f) - 15)): bad.append(f"{at} 既存の例文と 16 字以上同じ: {o[:40]}"); break
        for f in [t1, w1, t2, w2] + [x[1] for x in xs]:
            if re.search(r"[們個這說時為來還會對沒過與於後將應該讓從樣邊覺學習點開關]", re.sub(r"「[^」]*」|“[^”]*”|『[^』]*』", "", f)): bad.append(f"{at} 繁体字か日本語の漢字が地の文にある: {f[:40]}")
        out[no] = {"no": no, "fill": {"q": q, "a": a, "x": xs, "t": t1, "w": w1}, "order": {"s": sp, "t": t2, "w": w2}}
    return bad, out

if __name__ == "__main__":
    only = sys.argv[1:]
    bad, data = [], {}
    for lv, part in PARTS:
        if only and f"{lv}_{part}" not in only: continue
        gram = grammar(lv)
        b, o = check(lv, part, gram)
        bad += b
        d = data.setdefault(lv, {"level": lv, "items": []})
        d["items"] += [{"title": gram[n][0], "mean": gram[n][1], **o[n]} for n in sorted(o)]
        print(f"{lv}_{part}: {len(o)} 項目, 誤り {len(b)}")
    seen = {}
    for lv, d in data.items():
        for i in d["items"]:
            for f in (i["fill"]["q"].replace("【】", i["fill"]["a"]), "".join(i["order"]["s"])):
                if norm(f) in seen: bad.append(f"{lv} @{i['no']} の文が {seen[norm(f)]} と同じ")
                seen[norm(f)] = f"{lv} @{i['no']}"
    if bad: sys.exit("\n".join(bad))
    if not only:
        os.makedirs(os.path.join(here, "wwwroot", "data"), exist_ok=True)
        for lv, d in data.items():
            open(os.path.join(here, "wwwroot", "data", lv + ".json"), "w", encoding="utf-8", newline="\n").write(json.dumps(d, ensure_ascii=False, separators=(",", ":")))
        print("wrote", sum(len(d["items"]) for d in data.values()) * 2, "questions")
