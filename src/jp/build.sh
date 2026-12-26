#!/bin/bash
set -e
cd "$(dirname "$0")"

# 画面に出す版。sw.js のキャッシュ名を正本にする。
# リリースのたびに sw.js の番号を上げれば、表示とキャッシュの入れ替えがずれない。
VER=$(sed -n 's/.*"tangocho-jp-\(v[0-9]\{1,\}\)".*/\1/p' ../../sw.js | head -1)
VER=${VER:-dev}

# 新形式：自包含（例文已注音，级别在第6字段）
wblk(){ local c="$1"; shift
  echo "_c=\"$c\";"
  for f in "$@" "add/out/$c.js"; do [ ! -f "$f" ] || grep '^W.push' "$f"; done; }   # add/out は add_build.py が分類ごとに作る

python add_build.py            # 五十音順の追加語彙 add/*.txt を検査し、add/out/<分類>.js を作る

{
echo "const VER=\"$VER\";"
cat freq.js                    # 文章に出た回数の段階（yourei_build.py が作る。新しい語を出す順に使う）
echo 'const VOCAB=[];'
echo 'let _c="";'
echo 'const P=s=>s.replace(/[（(][^）)]*[）)]/g,"");'
echo 'const W={push:a=>VOCAB.push({_t:"V",w:a[0],r:a[1],c:a[2],ex:P(a[3]),exc:a[4],f:a[3],lv:a[5],cat:_c})};'
# 対訳タブの聴解の一覧（texts/choukai/N2/2024-07.md → "N2/2024-07"）。取り込みは choukai_import.py
echo "const CK=[$(cd ../../texts/choukai 2>/dev/null && ls */*.md | sed 's/\.md$//; s/.*/"&"/' | paste -sd, -)];"
# 同じく例文と会話（texts/reibun/N2.md → "R/N2"）。取り込みは reibun_import.py
echo "const RB=[$(cd ../../texts/reibun 2>/dev/null && ls *.md | sed 's/\.md$//; s/.*/"R\/&"/' | paste -sd, -)];"

# ---- 動詞（最优先）----
wblk "動詞・自他ペア"   w01.js w02.js
wblk "動詞・複合動詞"   w03.js w04.js w05.js
wblk "動詞・和語"       w31.js w06.js w07.js w08.js
wblk "動詞・上級"       w09.js
wblk "動詞・する"       w10.js
# ---- 形容詞・副詞 ----
wblk "形容詞"           w32.js w11.js w12.js
wblk "副詞・接続"       w33.js w13.js w25.js
wblk "オノマトペ"       w34.js w14.js
# ---- 名詞 ----
wblk "名詞・抽象"       w35.js w15.js w16.js
wblk "名詞・社会経済"   w36.js w17.js w18.js
wblk "名詞・人と心理"   w19.js
wblk "名詞・生活と身体" w20.js
wblk "名詞・自然と科学"
# ---- 実務 ----
wblk "職場・ビジネス"   w37.js w21.js
wblk "IT・開発"         w38.js w22.js
# ---- その他 ----
wblk "カタカナ語"       w39.js w23.js
wblk "慣用句・四字熟語" w40.js w24.js
} > data.js
# 追加語彙の分類が上の並びにないと黙って落ちるので、語数を数えて止める
want=$(cat w[0-9][0-9].js $(ls add/out/*.js 2>/dev/null) | grep -c '^W.push')
[ "$(grep -c '^W.push' data.js)" -eq "$want" ] || { echo "語彙の数が合わない（$want 語のはず）"; exit 1; }
awk '/__DATA__/{ while((getline l < "data.js")>0) print l; next } /__SYNC__/{ while((getline l < "../sync.js")>0) print l; next } {print}' part2.html > body.html
cat part1.html body.html > app.html
{ printf '%s' '<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="藍の単語帳"><meta name="theme-color" content="#EEF0F3">'
  cat part1.html; printf '%s' '</head><body>'; cat body.html; printf '%s' '</body></html>'
} > jlpt-tangocho.html
# ---- GitHub Pages 用 (PWA: manifest + service worker) ----
OUT=../..
{ printf '%s' '<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="藍の単語帳"><meta name="theme-color" content="#1B3A66"><link rel="manifest" href="./manifest.webmanifest"><link rel="apple-touch-icon" href="./apple-touch-icon.png"><link rel="icon" href="./icon-192.png">'
  cat part1.html; printf '%s' '</head><body>'; cat body.html
  printf '%s' '<script>if("serviceWorker" in navigator)addEventListener("load",()=>{var had=!!navigator.serviceWorker.controller;navigator.serviceWorker.register("./sw.js").catch(function(){});navigator.serviceWorker.addEventListener("controllerchange",function(){if(had&&window.__newVer)window.__newVer()})});</script></body></html>'
} > $OUT/index.html

echo "version: $VER"
echo "built: $(grep -c '^[VW]\.push' data.js) vocab"
