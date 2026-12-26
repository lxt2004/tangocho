"""単語カードに出す「実際の用例」と、新しい語を出す順（文章に多く出た語から）を作る。

  PYTHONUTF8=1 python src/jp/yourei_build.py      （先に build.sh で data.js を作っておく）

対訳タブの全文（texts/）を形態素に分け、語彙 data.js と照らし合わせて次を書く。
  yourei/3.json 2.json 1.json   レベルごとの用例。カードを開いたときに読む
  src/jp/freq.js                出てきた節の数による段階（build.sh が data.js に入れる）
texts/ か語彙を変えたら作り直す（節の番号がずれると「対訳で開く」が違う所を開く）。

間違った文を出さないための決まり：
  1. 語の漢字の読みは、本文のふりがなと一致すること（汚れ よごれ／けがれ などを分ける）
  2. ひらがなの語と漢字 1 字の語は意味がいくつもあるので、中国語訳に語義の言葉があるときだけ採る
  3. ほかの語の一部（書き出す の 出す、接尾辞の 部 など）は採らない
必要：fugashi, unidic-lite。Windows の API で繁体字を簡体字にして比べる（表示は原文のまま）。
"""
import ctypes, json, os, re, subprocess, sys, tempfile
from collections import defaultdict
import fugashi

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "../..")
KAN = "一-龠々〆ヶ"
STOP = set("的地得了着过在是有不人一个这那上下中大小来去出到和与为以可能会要就也都很被把使用对方面事物时样子某种")

# 一覧（-v）を目で見て、別の意味・別の語の一部だったので用例を出さない語
NG = set("""擦る 見張る 見張り 見習い 思い切り ないし 何で 前～ 数 往生 自転 幼稚 水平 覚醒 坊主 加減 教科 意地 勝手 配給
骨が折れる ベスト""".split())

def simp(s):
    n = len(s) + 8; b = ctypes.create_unicode_buffer(n)
    r = ctypes.windll.kernel32.LCMapStringEx("zh-CN", 0x02000000, s, len(s), b, n, None, None, 0)
    return b[:r] if r else s
def hira(s): return re.sub("[ァ-ヶ]", lambda m: chr(ord(m[0]) - 96), s)

def load_vocab():
    js = "const V=new Function(require('fs').readFileSync(process.argv[1],'utf8')+';return VOCAB')();process.stdout.write(JSON.stringify(V.map(v=>[v.w,v.r,v.c,v.lv,v.cat,v.ex])))"
    return json.loads(subprocess.run(["node", "-e", js, os.path.join(HERE, "data.js")], capture_output=True, check=True).stdout.decode("utf-8"))

def head_reading(w, r):
    """w の最後の漢字までの部分と、その読み。上がる/あがる → (上, あ)"""
    m = re.search("^.*[" + KAN + "]", w)
    if not m: return "", ""
    h, tail = m[0], hira(w[m.end():]); r = hira(r)
    return (h, r[:len(r) - len(tail)]) if r.endswith(tail) else (h, None)

def glosses(c):
    c = re.sub(r"〈[^〉]*〉|（[^）]*）|\([^)]*\)", "", simp(c))
    return [x for x in (re.sub("^[…~～]+|[…~～]+$|[的地]$", "", g.strip()) for g in re.split(r"[；;，,、/。・\s]+", c)) if x]

def gscore(gs, cn):
    best = 0
    for g in gs:
        if g in cn: best = max(best, 3 if len(g) > 1 else 2)
        elif len(g) > 2 and any(g[i:i+2] in cn and not (set(g[i:i+2]) <= STOP) for i in range(len(g) - 1)): best = max(best, 2)
        elif any(ch in cn for ch in g if ch not in STOP): best = max(best, 1)
    return best

def parse_ruby(s):
    """{漢字|かな} を外した文と、ふりがなの範囲 [(始, 終, かな)]"""
    out, spans, p = "", [], 0
    for m in re.finditer(r"\{([^|{}]*)\|([^}]*)\}", s):
        out += s[p:m.start()]; a = len(out); out += m[1]; spans.append((a, len(out), hira(m[2]))); p = m.end()
    return out + s[p:], spans

def reading(plain, spans, a, b):
    """plain[a:b] の読み。ふりがなの途中で切れるときと、漢字にふりがながないときは None"""
    r, i = "", a
    while i < b:
        sp = next((s for s in spans if s[0] <= i < s[1]), None)
        if sp:
            if sp[0] != i or sp[1] > b: return None
            r += sp[2]; i = sp[1]
        elif re.match("[" + KAN + "]", plain[i]): return None
        else: r += hira(plain[i]); i += 1
    return r

SPK = re.compile(r"^(?:\{[^}]*\}|[^：:。、{}]){1,8}[：:]\s*")
def split_s(s): return [x for x in re.findall(r"[^。？！?!]+[。？！?!]*[」』）]*", s) if x.strip()]

def main():
    vocab = load_vocab()
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "lines.txt"); subprocess.run(["node", os.path.join(HERE, "yourei_dump.js"), f], check=True)
        lines = [json.loads(x) for x in open(f, encoding="utf-8").read().split("\n")]
    by = defaultdict(list); info = []
    for i, (w, r, c, lv, cat, ex) in enumerate(vocab):
        if w in NG: info.append(None); continue
        s = re.sub(r"[〜～]|（[^）]*）", "", w); r2 = re.sub(r"[〜～]|（[^）]*）", "", r)
        if cat == "動詞・する" and len(s) > 3 and s.endswith("する") and r2.endswith("する"): s, r2 = s[:-2], r2[:-2]
        nk = len(re.findall("[" + KAN + "]", s))
        sure = nk >= 2 or (len(s) >= 3 and re.fullmatch("[ァ-ヶー・]+", s) is not None)
        info.append((s, *head_reading(s, r2), glosses(c), nk, sure, cat.startswith("動詞") and cat != "動詞・する", ex))
        by[s].append(i)
    tag = fugashi.Tagger(); secs = defaultdict(set); cand = defaultdict(list); seen = set()
    for doc, k, sname, pi, li, jp, cn in lines:
        if doc in ("R/N4", "R/N5"): continue          # 自作の例文は「実際の用例」ではない
        a, b = SPK.match(jp), SPK.match(cn)
        if a and b: jp, cn = jp[a.end():], cn[b.end():]
        opt = re.match(r"\d\\?\.\s*", jp) is not None      # 選択肢「1\\. …」。番号を外し、ほかに文がなければ使う
        if opt: jp, cn = (re.sub(r"^\d\\?\.\s*", "", x) for x in (jp, cn))
        if jp in seen: continue                       # 毎回同じ問題文などは 1 回だけ数える
        seen.add(jp)
        js, cs = split_s(jp), split_s(cn)
        units = list(zip(js, cs)) if len(js) == len(cs) else [(jp, cn)]
        for ju, cu in units:
            ju, cu = ju.strip(), cu.strip(); plain, spans = parse_ruby(ju); cs_ = simp(cu)
            toks, pos = [], 0
            for t in tag(plain):
                p = plain.find(t.surface, pos); toks.append((p, p + len(t.surface), t)); pos = p + len(t.surface)
            # 本文のふりがなが辞書の読みと違う文は、誤りかもしれないので後回しにする
            odd = 0
            for p, q, t in toks:
                rd = reading(plain, spans, p, q)
                if rd and t.feature.kana and rd != hira(t.feature.kana): odd += 1
            for i in range(len(toks)):
                for j in range(i, min(i + 8, len(toks))):
                    p, q, last = toks[i][0], toks[j][1], toks[j][2]
                    pre = plain[p:toks[j][0]]
                    for base in {pre + last.surface, pre + (last.feature.orthBase or last.surface)}:
                        for vi in by.get(base, ()):
                            s, hd, hr, gs, nk, sure, isv, ex = info[vi]
                            f = toks[i][2].feature; prev = toks[i-1][2].feature if i and toks[i-1][1] == p else None
                            if i == j and f.pos1 in ("接尾辞", "接頭辞", "助詞", "助動詞") : continue
                            if not isv and i == j and f.pos1 == "動詞" and base != last.feature.orthBase: continue   # 名詞「負け」に動詞「負けちゃった」
                            if isv and last.feature.pos1 != "動詞" : continue
                            if i == j and f.pos1 == "動詞" and prev and prev.pos1 == "動詞" and (prev.cForm or "").startswith("連用形"): continue
                            if nk == 1 and len(s) == 1 and ((prev and prev.pos1 in ("名詞", "接頭辞") ) or (j + 1 < len(toks) and toks[j+1][2].feature.pos1 in ("名詞", "接尾辞"))): continue
                            if re.fullmatch("[ァ-ヶー]+", s) and (re.match("[ァ-ヶー]", plain[q:q+1]) or p and re.match("[ァ-ヶー]", plain[p-1])): continue
                            if hd:
                                if hr is None or not plain[p:q].startswith(hd): continue
                                if reading(plain, spans, p, p + len(hd)) != hr: continue
                            g = gscore(gs, cs_)
                            if not hd and not sure and g < 2: continue
                            secs[vi].add((doc, k))
                            if not sure and g < 2: continue
                            n = len(plain)
                            if n < 8 or n > 90 or plain == ex: continue
                            lv = "N%d" % vocab[vi][3]
                            src = 3 if doc.startswith(lv + "/") else 2 if doc[0] == "N" else 1 if doc in ("R/N1", "R/N2", "R/N3") else 0
                            ln = (0 if 14 <= n <= 45 else 1 if n <= 65 else 2) + opt
                            cand[vi].append(((-min(g, 2) - (g == 3), odd > 0, ln, -src, n), doc, k, pi, li, p, q, ju, cu))
    os.makedirs(os.path.join(ROOT, "yourei"), exist_ok=True)
    tot = {}
    for lv in (3, 2, 1):
        sent, idx, words = [], {}, {}
        for vi, v in enumerate(vocab):
            if v[3] != lv or vi not in cand: continue
            got, used = [], set()
            for c in sorted(cand[vi], key=lambda c: (c[0], c[1:5])):
                if (c[1], c[2]) in used or used and c[0][0] > -2: continue   # 2 つめは語義が訳にはっきり出ている文だけ
                used.add((c[1], c[2])); key = (c[1:5], c[7])
                if key not in idx: idx[key] = len(sent); sent.append([c[1], c[2], c[3], c[4], c[7], c[8]])
                got.append([idx[key], c[5], c[6]])
                if len(got) == 2: break
            words[v[0] + "/" + v[1]] = [x for g in got for x in g]
        tot[lv] = (sum(v[3] == lv for v in vocab), len(words), len(sent))
        with open(os.path.join(ROOT, "yourei", "%d.json" % lv), "w", encoding="utf-8", newline="\n") as fo:
            fo.write('{"s":[\n' + ",\n".join(json.dumps(s, ensure_ascii=False, separators=(",", ":")) for s in sent) +
                     '\n],"w":' + json.dumps(words, ensure_ascii=False, separators=(",", ":")) + "}\n")
    # 段階：4 = 20 節以上、3 = 8〜19、2 = 3〜7、1 = 1〜2（出てこない語は書かない）
    band = defaultdict(list)
    for vi, v in enumerate(vocab):
        n = len(secs.get(vi, ()))
        if n: band[4 if n >= 20 else 3 if n >= 8 else 2 if n >= 3 else 1].append(v[0] + "/" + v[1])
    with open(os.path.join(HERE, "freq.js"), "w", encoding="utf-8", newline="\n") as fo:
        fo.write("const FREQ={" + ",".join('%d:"%s"' % (b, " ".join(x.replace(" ", "_") for x in band[b])) for b in (4, 3, 2, 1)) + "};\n")
    print("level: [words, with examples, sentences]", tot); print("bands", {b: len(x) for b, x in band.items()})
    if "-v" in sys.argv:                              # 目で確かめる一覧：語義の言葉が訳に見つからなかった語
        for vi in sorted(cand):
            c = min(cand[vi], key=lambda c: (c[0], c[1:5])); v = vocab[vi]
            if c[0][0] > -2 or not info[vi][5] and c[0][0] > -3:
                t = parse_ruby(c[7])[0]
                print("%s｜%s｜%d｜%s【%s】%s" % (v[0] if v[0] == v[1] else v[0] + " " + v[1], v[2], -c[0][0], t[max(0, c[5]-12):c[5]], t[c[5]:c[6]], t[c[6]:c[6]+9]))
main()
