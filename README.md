# 藍の単語帳ほか

| ページ | URL | 中身 |
|---|---|---|
| 藍の単語帳（日本語 / JLPT） | `/tangocho/` | 語彙 12254 |
| 文法模試 | `/tangocho/moshi/` | N5〜N1 の文法 599 項目・1198 問。練習・模擬試験・復習。Blazor WebAssembly |
| 疑問メモ | `/tangocho/gimon/` | 対訳の例文で誤りかもしれない所の記録（原文は直していない） |
| AI 小組 講解資料 | `/tangocho/ai/` | 案件マッチングの解説・要件書・画面モック（元のファイルのまま） |
| lab | `/tangocho/lab/` | 日语学习方案（`lab/日语学习方案.md` を元のまま置き、index.html が整形して表示） |
| 五目並べ | `/tangocho/game/` | 1 画面で 2 人で遊ぶ。Blazor WebAssembly |
| ホーム | `/tangocho/home/` | 上の全ページへのリンク。ページを足したら `home/index.html` にも足す |

単語帳は単一ページアプリ。全例文にふりがな、三段階のレベル分け、間隔反復（SRS）、
音声読み上げ、毎日のノルマ・連続日数・バッジを備える。
**カードを 1 枚ずつ**出す作りで、
一覧は探すとき用に残してある（種類ごとに「前回の続き」を覚える）。

## 構成

```
/                     ← GitHub Pages の公開ルート（単語帳）
  index.html          ビルド成果物
  sw.js  manifest  icons
  src/jp/             単語帳のソース
```

`src/` 以下がソースの正本。ルートの `index.html` などはそこからビルドした成果物で、
`src/*/build.sh` を実行すれば必ず再生成できる。

## ビルド

```bash
cd src/jp && ./build.sh     # → /index.html
cd src/game && ./build.sh   # → /game/（.NET SDK 11）
cd src/moshi && ./build.sh  # → /moshi/（.NET SDK 11。先に問題を検査し、誤りがあれば止まる）
```

## 文法模試の問題

`src/moshi/q/N3_a.txt`（1〜60）・`N3_b.txt`（61〜）などが正本で、書式は `src/moshi/q_build.py` の冒頭にある。
文法名と意味は `texts/reibun/N?.md` から取る。問題文・解説は AI が書き、別の AI が答えを見ずに解いて点検した。
画面に出る番号 `N3-11-f` は N3 の 11 番の空所補充、`-o` は並べ替え。直したら `build.sh` を実行する。

## 対訳タブの聴解（JLPT 過去問）

対訳タブの教材選択で、01–113 のほかに N1・N2・N3 の聴解（2010〜2026 年）を読める。
本文は `texts/choukai/N2/2024-07.md` の形で置き、一覧は `build.sh` がこのフォルダから作る。
新しい回を足すときは、元のフォルダ（`N1_聴解/2026年12月_N1聴解_假名中文对照.md` の形）から取り込んでビルドする。

```bash
cd src/jp && python3 choukai_import.py <元のフォルダ> && ./build.sh
```

「参考答案」は押すまで隠し、読み上げでは話し手の名前（`**女**：`）を読まない。

同じ教材選択に N1・N2・N3 の「例文と会話」（各 120 組）もある。`texts/reibun/N2.md` の形で、
元の `N2例文_转录_振假名_ruby.md` を `reibun_import.py` で 01–113 と同じ JP:/CN: 形式に組み直したもの。
会話は日本語と中国語を 1 行ずつ組にする（折り返し行はつなぎ、「中譯」の見出しは捨てる）。
各組の文法名と意味は `src/jp/n1_bunpou_mei.txt`〜`n3_bunpou_mei.txt`（再生リスト「Ｎ１〜Ｎ３文法一覧」と同じ並び）にあり、`bunpou_mei.py` が見出しに付ける。

```bash
cd src/jp && python3 reibun_import.py <元のフォルダ>/N*例文_转录_振假名_ruby.md && python3 bunpou_mei.py && ./build.sh
```

N4・N5 は自作の「文法と例文」（120 項目・119 項目、会話なし。例文は 2 つ以上で、語・形・用法が複数ある項目はその分だけ並べる）。項目と順番は YouTube 再生リスト「Ｎ４文法一覧」「Ｎ５文法一覧」（出口日語）に合わせてある。`src/jp/n4_bunpou.txt`・`n5_bunpou.txt` が正本で、
`bunpou_build.py` がふりがな漏れなどを検査して `texts/reibun/N4.md`・`N5.md` を作る。

```bash
cd src/jp && python3 bunpou_build.py && ./build.sh
```

## データを増やすとき

- 語彙：`src/jp/add/01.txt`〜`14.txt`（五十音で 14 に分けた 1 行 1 語。書式は `add_build.py` の冒頭）に追記。
  `build.sh` が検査して分類ごとに組み込む。もとの `wNN.js` を直したら `python3 wcheck.py w*.js`
- 検査は 字段数・レベル・ふりがな網羅・括弧の衝突・全体重複・想定外の文字体系 を見る。
  **0 件になるまで直す**
- 新しい分類を足したら `build.sh` の `wblk` の行も足すこと

注意点：
- ふりがなは `漢字(かんじ)` 記法。注釈には全角括弧ではなく `〔〕` を使う
- **読み上げは注音に合わせる**。見出し語は漢字ではなく読み（第2フィールド）を鳴らし、
  例文は `part2.html` の `YOMI`（読みが割れる語の一覧）に載っている語だけ仮名に開いてから
  音声エンジンに渡す。「十分」を「じゅうぶん」と読まれるような食い違いを防ぐためで、
  一覧にない語も、例文どうしで読みが割れていれば少数派のほうを自動で仮名に開く（`YOMI2`）
- 学習記録は localStorage（キー `ai-no-tangocho/v1`）
- カードの「実際の用例」は `yourei/<レベル>.json`。`texts/` か語彙を変えたら `build.sh` → `python src/jp/yourei_build.py` → `build.sh` で作り直す
  （節・段落・行の番号で「対訳」を開くため）。`-v` で、語義が訳にはっきり出ていない用例の一覧が出る。おかしい語は `NG` に足す
- `.github/workflows/keepalive.yml` が 3 日に 1 回データベースに問い合わせ、Supabase の無料枠の自動停止を防ぐ
- 新しい語は N3 → N2 → N1 の順。同じレベルの中は、対訳タブの文章に多く出た語の段（`src/jp/freq.js`）から、全分類を混ぜて出す（`NEWPOS`）。1 日の数は `st.cfg.perDay`、
  その日に始めた数は `st.fresh`。「既知」（採点 4）は最後の BOX に入れ、ノルマにも新しい語にも数えない

## 端末間の同期

学習記録を Supabase に置いて、iPhone と PC で共有できる。同期の処理は `src/sync.js` に
まとめてあり、`src/jp/build.sh` が `part2.html` の `/*__SYNC__*/` の位置に差し込む。
`src/sync.js` の `SB_URL` / `SB_KEY` が空のあいだは何もしない（いままでどおり端末内だけ）。
行は `app` 列（＝保存キー `LS`）で分ける。

1. Supabase でプロジェクトを作り、SQL Editor で次を実行する

   ```sql
   create table progress (
     user_id uuid not null references auth.users on delete cascade,
     app text not null,
     data jsonb not null,
     updated_at timestamptz default now(),
     primary key (user_id, app)
   );
   alter table progress enable row level security;
   create policy "own progress" on progress
     for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
   ```

2. Authentication → Sign In / Providers で **Confirm email を切る**（`mailer_autoconfirm`）。
   ログインはメールとパスワードで、メールは送らない。無料枠では文面を変えられず確認コードを
   載せられないうえ、リンクで入る方式だと、ホーム画面に置いた PWA ではなく Safari の側が
   ログインしてしまうため
3. Project Settings → API Keys の **publishable** キーと Project URL を `src/sync.js` の
   `SB_URL` / `SB_KEY` に入れる。公開してよい鍵で、他人の行は RLS で読めない（anon には権限も与えていない）
4. sw.js の番号を上げてビルドし、push する

いま使っているプロジェクトは `ildwcfbsuuiuhnkdknys`（東京）。

混ぜ方：単語ごとの記録は書き換えた時刻（`st.t`）が新しいほう、枚数は端末ごと（`st.cnt`）に
持って足し合わせる、達成日・バッジは和集合、設定は最後に保存したほう。
「学習記録を消す」「ファイルから読み込む」をすると `st.resetAt` が進み、ほかの端末もそれに揃う。

## 版（バージョン）

画面右上のバーに `v5` のような版が出る。GitHub Pages に出ている版と手元で開いた版を
見くらべれば、新しいものを掴めているか（＝キャッシュから古い版が出ていないか）が分かる。

正本は `sw.js` のキャッシュ名（`tangocho-jp-v5` など）で、
`build.sh` がそこから読んで `const VER` として埋め込む。**公開するときは sw.js の番号を
1つ上げてからビルドする**。番号を上げると古いキャッシュが捨てられ、開いている端末には
「新しい版があります。」の帯が出る。

```bash
sed -i 's/tangocho-jp-v5/tangocho-jp-v6/' sw.js && (cd src/jp && ./build.sh)
```

## 公開設定

Settings → Pages → `Deploy from a branch` / `main` / `/ (root)`
