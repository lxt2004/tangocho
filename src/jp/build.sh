#!/bin/bash
set -e
cd "$(dirname "$0")"

# 画面に出す版。sw.js のキャッシュ名を正本にする。
# リリースのたびに sw.js の番号を上げれば、表示とキャッシュの入れ替えがずれない。
VER=$(sed -n 's/.*"tangocho-jp-\(v[0-9]\{1,\}\)".*/\1/p' ../../sw.js | head -1)
VER=${VER:-dev}

# 会話の新形式ブロック（$1=分類名, 残り=ファイル）
sblk(){ local c="$1"; shift
  local any=0; for f in "$@"; do [ -f "$f" ] && any=1; done
  [ $any -eq 1 ] || return 0
  echo "_c=\"$c\";"
  for f in "$@"; do [ -f "$f" ] && grep '^SW.push' "$f"; done; }
# 新形式：自包含（例文已注音，级别在第6字段）
wblk(){ local c="$1"; shift
  echo "_c=\"$c\";"
  for f in "$@" "add/out/$c.js"; do [ ! -f "$f" ] || grep '^W.push' "$f"; done; }   # add/out は add_build.py が分類ごとに作る

python add_build.py            # 五十音順の追加語彙 add/*.txt を検査し、add/out/<分類>.js を作る

{
echo "const VER=\"$VER\";"
echo 'const VOCAB=[],SPK=[];'
echo 'let _c="",_L="",_i=0,F=[];'
echo 'const P=s=>s.replace(/[（(][^）)]*[）)]/g,"");'
printf 'const '; cat lv.js
echo 'const W={push:a=>VOCAB.push({_t:"V",w:a[0],r:a[1],c:a[2],ex:P(a[3]),exc:a[4],f:a[3],lv:a[5],cat:_c})};'
echo 'const S={push:a=>SPK.push({_t:"S",jp:a[0],zh:a[1],note:a[2]||"",f:F[_i],lv:+_L[_i++],cat:_c})};'
# 新形式：自包含（例文/本文は注音済み、級は最終フィールド）
echo 'const SW={push:a=>SPK.push({_t:"S",jp:P(a[0]),zh:a[1],note:a[2]||"",f:a[0],lv:a[3],cat:_c})};'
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

# ---- 会話 ----
echo '_L=LV.s1;_i=0;'; cat fs1.js
awk -v SPEC='10:朝会・進捗報告;15:確認・すり合わせ;9:依頼・お願い;11:断る・反対する;10:謝罪・障害報告' -f tag.awk s1.js | grep -v '^//'
echo '_L=LV.s2;_i=0;'; cat fs2.js
awk -v SPEC='15:会議・発表;11:電話・メール;14:案件面談・自己紹介;19:雑談・関係づくり' -f tag.awk s2.js

# ---- 会話（自包含・追加分。職場と IT 中心）----
# 番号は SPK の並び順で決まる。既存の 114 のうしろに足すこと
sblk "設計・仕様の相談"       sw01.js
sblk "コードレビュー"         sw02.js
sblk "障害対応・原因調査"     sw03.js
sblk "リリース・デプロイ"     sw04.js
sblk "テスト・品質"           sw05.js
sblk "見積り・スケジュール"   sw06.js
sblk "チケット・タスク管理"   sw07.js
sblk "顧客・エンドユーザー"   sw08.js
sblk "ベンダー・他社調整"     sw09.js
sblk "常駐先・派遣"           sw10.js
sblk "勤怠・社内手続き"       sw11.js
sblk "面談・評価・キャリア"   sw12.js
sblk "オンライン会議"         sw13.js
sblk "新人・後輩への説明"     sw14.js
sblk "上司への相談・報告"     sw15.js
sblk "データベース・SQL"      sw16.js
sblk "インフラ・クラウド"     sw17.js
sblk "セキュリティ"           sw18.js
sblk "AI・生成AI"             sw19.js
sblk "仕様書・ドキュメント"   sw20.js
sblk "社内チャット・短文"     sw21.js
sblk "客先訪問・出張"         sw22.js
sblk "ランチ・飲み会・雑談"   sw23.js
sblk "体調・休暇・家庭"       sw24.js
sblk "トラブル・クレーム"     sw25.js
sblk "引き継ぎ・異動"         sw26.js
sblk "会議の進行・司会"       sw27.js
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
echo "built: $(grep -c '^[VW]\.push' data.js) vocab / $(grep -cE '^(S|SW)\.push' data.js) speak"
