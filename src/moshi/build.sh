#!/bin/bash
# 文法模試（Blazor WebAssembly）→ /moshi/。.NET SDK 11 と python が要る
set -e
cd "$(dirname "$0")"
export PYTHONIOENCODING=utf-8
[ "$1" = nodata ] || python q_build.py
rm -rf bin/publish bin/src
mkdir -p bin/src
v=$(cat wwwroot/data/*.json | md5sum | cut -c1-8)
cp -r Moshi.csproj Program.cs Core.cs App.razor wwwroot bin/src/
sed -i "s/DATA_VERSION/$v/" bin/src/App.razor        # データが変わったら別の URL で読ませる
dotnet publish bin/src/Moshi.csproj -c Release -o bin/publish --nologo -v q
test -f bin/publish/wwwroot/index.html
rm -rf ../../moshi                     # 名前にハッシュが付くので、古い版のファイルを残さない
cp -r bin/publish/wwwroot ../../moshi
rm -f ../../moshi/_framework/*.map
v=$(md5sum ../../moshi/_framework/blazor.webassembly.js | cut -c1-8)
sed -i "s|blazor.webassembly.js\"|blazor.webassembly.js?v=$v\"|" ../../moshi/index.html
echo "built: moshi/ $(du -sh ../../moshi | cut -f1)"
