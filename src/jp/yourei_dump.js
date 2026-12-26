/* 対訳の全文を、アプリと同じ parseMd で読んで 1 行ずつ出す（yourei_build.py が呼ぶ）。
   アプリの関数をそのまま使うので、節の番号が「対訳」タブとずれない。
   出力：1 行 1 JSON [教材, 節の番号, 節の名前, 段落, 行, 日本語（{漢字|かな}）, 中国語] */
const fs = require("fs"), path = require("path"), root = path.join(__dirname, "../..");
const src = fs.readFileSync(path.join(__dirname, "part2.html"), "utf8").replace(/\r/g, "");
const cut = (a, b) => { const i = src.indexOf(a), j = src.indexOf(b, i); if(i < 0 || j < 0) throw new Error("part2.html に見つからない: " + a); return src.slice(i, j); };
const parseMd = new Function("esc", cut("const mdInline =", "function loadMd(") + "return parseMd;")(s => s);
const ls = d => fs.readdirSync(path.join(root, d)).filter(f => f.endsWith(".md")).map(f => f.slice(0, -3)).sort();
const docs = [["01-113", "texts/01-113.md", false],
  ...ls("texts/reibun").map(f => ["R/" + f, "texts/reibun/" + f + ".md", false]),
  ...["N1", "N2", "N3"].flatMap(l => ls("texts/choukai/" + l).map(f => [l + "/" + f, "texts/choukai/" + l + "/" + f + ".md", true]))];
const rb = s => s.replace(/<ruby>([^<]*)<rt>([^<]*)<\/rt><\/ruby>/g, "{$1|$2}").replace(/<[^>]+>/g, "");
const out = [];
for(const [id, file, ck] of docs)
  parseMd(fs.readFileSync(path.join(root, file), "utf8"), ck).secs.forEach((s, k) => s.paras.forEach((p, pi) => p.forEach((l, li) => {
    const z = p[li + 1];
    if(l.t === "jp" && z && z.t === "zh") out.push(JSON.stringify([id, k, s.name, pi, li, rb(l.html), rb(z.html)]));
  })));
fs.writeFileSync(process.argv[2], out.join("\n"));
console.log("lines", out.length);
