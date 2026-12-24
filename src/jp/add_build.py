"""add/*.txt（五十音順の追加語彙）を検査し、分類ごとに add/out/<分類>.js（W.push 形式）を作る

  python3 add_build.py 03        そのファイルだけ検査する（何も書き出さない）
  python3 add_build.py           全部を検査し、誤りがなければ書き出す（build.sh が呼ぶ）

1 行 1 語。区切りは |（半角）。# で始まる行は無視
  級|分類|表記|よみ|中国語|例文（漢字(かな) 記法）|例文の訳
  3|形容詞|賢い|かしこい|聪明的|この犬(いぬ)はとても賢(かしこ)い。|这条狗很聪明。
"""
import re, sys, os, glob, subprocess, json
here = os.path.dirname(os.path.abspath(__file__)); os.chdir(here)
CATS = "動詞・自他ペア 動詞・複合動詞 動詞・和語 動詞・上級 動詞・する 形容詞 副詞・接続 オノマトペ 名詞・抽象 名詞・社会経済 名詞・人と心理 名詞・生活と身体 名詞・自然と科学 職場・ビジネス IT・開発 カタカナ語 慣用句・四字熟語".split()
# 五十音の範囲。よみ（ひらがな）を文字列で比べる
EDGE = ["あ", "う", "か", "き", "け", "さ", "しゃ", "せ", "た", "て", "は", "ふ", "ま", "や", "ゟ"]
K = r"[一-龯々〆ヶ]"
RUBY = re.compile("(" + K + r"+)\(([ぁ-ゖー]+)\)")
hira = lambda s: re.sub("[ァ-ヶ]", lambda m: chr(ord(m[0]) - 96), s)
strip = lambda s: re.sub(r"[（(][^）)]*[）)]", "", s)

def part(yomi):
    # 濁点・半濁点は清音の位置に入れる（が → か）
    import unicodedata
    y = "".join(c for c in unicodedata.normalize("NFD", hira(yomi)) if c not in "\u3099\u309a").replace("ぁ","あ").replace("ぃ","い").replace("ぅ","う").replace("ぇ","え").replace("ぉ","お")
    for i in range(14):
        if EDGE[i] <= y < EDGE[i + 1]: return f"{i + 1:02d}"
    return "14"

def old():
    """add 以外の既存語彙 [表記, よみ, 中文, 例文(注音), 訳, 級, 分類]（data.js を作らずに、ソースから読む）"""
    out = []
    for f in sorted(glob.glob("w[0-9][0-9].js")):
        for l in open(f, encoding="utf-8"):
            if l.startswith("W.push("): out.append(json.loads(l.strip()[7:-2]))
    return out

def read(path):
    bad, rows = [], []
    for n, l in enumerate(open(path, encoding="utf-8"), 1):
        l = l.rstrip("\r\n")
        if not l.strip() or l.startswith("#"): continue
        at = f"{os.path.basename(path)}:{n}"
        f = [x.strip() for x in l.split("|")]
        if len(f) != 7 or not all(f): bad.append(f"{at} 欄が 7 つでない: {l[:40]}"); continue
        lv, cat, w, r, c, ex, zh = f
        at += f" {w}"
        if lv not in "123": bad.append(f"{at} 級が 1〜3 でない")
        if cat not in CATS: bad.append(f"{at} 分類がない: {cat}")
        if not re.fullmatch("[ぁ-ゖー・]+", r): bad.append(f"{at} よみはひらがなだけ: {r}")
        if part(r) != os.path.basename(path)[:2]: bad.append(f"{at} は担当の範囲外（{part(r)}）")
        rest = RUBY.sub("", ex)
        if re.search(K + "|[()（）]", rest): bad.append(f"{at} ふりがな漏れか括弧: {rest[:40]}")
        if re.search(r"[()（）\"\\]", w + c + zh): bad.append(f"{at} 括弧か引用符は使えない（注釈は〔〕、引用は“”）")
        if re.search("[ぁ-ゖァ-ヶ]", re.sub("「[^」]*」|～[ぁ-ゖ]*", "", c + zh)): bad.append(f"{at} 中国語の欄にかながある")
        if re.search(r"[個這說時為來還會對沒過與於後將應該讓從樣邊覺學習點開關對発変気図実業産価団県売読験駅駆悪帰図芸観権済経続総]", c + zh): bad.append(f"{at} 繁体字か日本の漢字: {c} / {zh}")
        # 例文にその語が出ているか（語の先頭の変わらない部分で見る）
        p = RUBY.sub(r"\1", ex); kana = RUBY.sub(r"\2", ex)
        stem = w[:-1] if len(w) > 1 and re.search("[ぁ-ゖ]$", w) else w
        rs = r[:-1] if len(r) > 2 else r
        if stem not in p and hira(rs) not in hira(kana): bad.append(f"{at} 例文に語が出ていない: {p}")
        rows.append([w, r, c, ex, zh, int(lv), cat, at])
    return bad, rows

if __name__ == "__main__":
    only = sys.argv[1:]
    bad, all_ = [], []
    for p in sorted(glob.glob("add/[0-9][0-9].txt")):
        if only and os.path.basename(p)[:2] not in only: continue
        b, rows = read(p); bad += b; all_ += rows
        print(f"{os.path.basename(p)}: {len(rows)} 語, 誤り {len(b)}")
    seen = {(x[0], hira(x[1])): "既存" for x in old()}
    for x in all_:
        k = (x[0], x[1])
        if k in seen: bad.append(f"{x[7]} は重複（{seen[k]}）")
        seen[k] = x[7]
    if bad: sys.exit("\n".join(bad))
    if not only:
        os.makedirs("add/out", exist_ok=True)
        for f in glob.glob("add/out/*.js"): os.remove(f)
        for c in CATS:
            rows = [x for x in all_ if x[6] == c]
            if rows: open(f"add/out/{c}.js", "w", encoding="utf-8", newline="\n").write("".join("W.push(" + json.dumps(x[:6], ensure_ascii=False) + ");\n" for x in rows))
        print("add:", len(all_), "語")
