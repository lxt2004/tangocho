#!/bin/bash
# 五目並べ（Blazor WebAssembly）→ /game/。.NET SDK 11 が要る
set -e
cd "$(dirname "$0")"
rm -rf bin/publish
dotnet publish -c Release -o bin/publish --nologo -v q
test -f bin/publish/wwwroot/index.html
rm -rf ../../game                      # 名前にハッシュが付くので、古い版のファイルを残さない
cp -r bin/publish/wwwroot ../../game
rm -f ../../game/_framework/*.map
# この 1 つだけは名前にハッシュが付かないので、?v= で更新が届くようにする
v=$(md5sum ../../game/_framework/blazor.webassembly.js | cut -c1-8)
sed -i "s|blazor.webassembly.js\"|blazor.webassembly.js?v=$v\"|" ../../game/index.html
echo "built: game/ $(du -sh ../../game | cut -f1)"
