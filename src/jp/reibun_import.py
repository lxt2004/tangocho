"""N1/N2/N3 の「例文と会話」を texts/reibun/N2.md に取り込む。

  python3 reibun_import.py N1例文_转录_振假名_ruby.md N2例文_转录_振假名_ruby.md ...

元の形（## 01 → ### 例文 の「- JP: … / CN: …」と、### 会話 の JP:/CN: のまとまり）を、
01–113 と同じ「JP: / CN: が交互に並ぶ段落」に組み直す。
会話は日本語と中国語を 1 行ずつ組にし、話し手（男：）は **男**： にして読み上げから外す。
行数が合わない会話は組にせず、日本語・中国語をそれぞれまとめて出す。
"""
import os, re, sys

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "texts", "reibun")
os.makedirs(out, exist_ok=True)
BR = re.compile(r"<br\s*/?>\s*$")

def spk(s):   # 「男：」「女A：」→ **男**：
    return re.sub(r"^([^：:<>]{1,6})[：:]", r"**\1**：", s, count=1)

SPK = re.compile(r"^[^：:<>]{1,6}[：:]")
def tidy(xs):
    """「中譯」の見出し行を捨て、途中で折り返した行（全角空白で始まる行、
    話し手つきの会話で話し手のない行）を前の行につなぐ。"""
    xs = [x for x in xs if x.strip() and not re.fullmatch(r"\s*(中譯|中译|翻譯|翻译)\s*[:：]?\s*", x)]
    talk = any(SPK.match(x.strip()) for x in xs)
    out = []
    for x in xs:
        if out and (x.startswith("　") or (talk and not SPK.match(x.strip()))):
            out[-1] += x.strip().lstrip("　")
        else:
            out.append(x.strip())
    return out

for f in sys.argv[1:]:
    lv = re.search(r"(N\d)", os.path.basename(f)).group(1)
    lines = open(f, encoding="utf-8").read().replace("\r", "").split("\n")
    res, warn = [], []
    title = next(l[2:] for l in lines if l.startswith("# "))
    res.append("# " + title)
    grp, mode, jp, cn, cur = None, None, [], [], None

    def flush_kaiwa():
        global jp, cn
        if not jp and not cn: return
        js, cs = tidy(jp), tidy(cn)
        res.append("")
        if len(js) == len(cs):
            for a, b in zip(js, cs):
                res.append("JP: " + spk(a) + "<br>"); res.append("CN: " + spk(b) + "<br>")
        else:
            warn.append(f"{grp}: 会話 JP {len(js)} 行 / CN {len(cs)} 行")
            res.extend("JP: " + spk(a) + "<br>" for a in js); res.append("")
            res.extend("CN: " + spk(b) + "<br>" for b in cs)
        jp, cn = [], []

    for raw in lines:
        l = BR.sub("", raw.rstrip())
        if raw.startswith("# "): continue
        if m := re.match(r"^##\s+(.*)", raw) if not raw.startswith("###") else None:
            flush_kaiwa(); grp = m.group(1).strip(); res += ["", "## " + grp]; mode = None; continue
        if m := re.match(r"^###\s+(.*)", raw):
            flush_kaiwa(); mode = m.group(1).strip(); continue
        if mode == "例文":
            if m := re.match(r"^-\s*JP[:：]\s*(.*)", l): res += ["", "JP: " + m.group(1) + "<br>"]
            elif m := re.match(r"^\s*CN[:：]\s*(.*)", l): res.append("CN: " + m.group(1) + "<br>")
            elif l.strip(): warn.append(f"{grp}: 例文の想定外の行 {l[:40]}")
        elif mode == "会話":
            if re.match(r"^JP[:：]\s*$", l): cur = jp; continue
            if re.match(r"^CN[:：]\s*$", l): cur = cn; continue
            if l.strip():
                if cur is None: warn.append(f"{grp}: 会話の想定外の行 {l[:40]}")
                else: cur.append(l)
        elif l.strip():
            warn.append(f"{grp}: 見出しの外の行 {l[:40]}")
    flush_kaiwa()
    open(os.path.join(out, lv + ".md"), "w", encoding="utf-8", newline="\n").write("\n".join(res) + "\n")
    print(lv, "groups:", sum(1 for r in res if r.startswith("## ")), "warnings:", len(warn))
    for w in warn: print("  ", w)
