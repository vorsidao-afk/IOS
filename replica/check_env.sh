#!/bin/bash
# ReplicaProbe 环境诊断（在 macOS 上运行，把整段输出贴回来即可）
#   cd <项目目录>/replica && bash check_env.sh
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE" || exit 1

echo "===== 1. 系统 ====="
uname -a
sw_vers 2>/dev/null || echo "(非 macOS)"

echo "===== 2. 工具链 ====="
printf "xcode-select : "; xcode-select -p 2>/dev/null || echo "未安装"
printf "clang        : "; (clang --version 2>/dev/null | head -1) || echo "缺失"
printf "ldid         : "; (command -v ldid || echo "缺失（brew install ldid）")
printf "codesign     : "; (command -v codesign || echo "缺失")
printf "plutil       : "; (command -v plutil || echo "缺失")
printf "ios-deploy   : "; (command -v ios-deploy || echo "缺失（可选，brew install ios-deploy）")

echo "===== 3. iOS SDK ====="
SDK="$(xcrun --sdk iphoneos --show-sdk-path 2>/dev/null || true)"
if [ -n "${SDK}" ]; then
  echo "SDK path    : $SDK"
  echo "SDK version : $(xcrun --sdk iphoneos --show-sdk-version 2>/dev/null)"
else
  echo "!! 没有 iOS SDK：请安装 Xcode（不是只要 CLT）"
fi

echo "===== 4. 签名身份 ====="
security find-identity -v -p codesigning 2>/dev/null | head -8 || echo "(读不到钥匙串)"

echo "===== 5. 源码语法检查（不链接、不产物）====="
if [ -n "${SDK}" ]; then
  xcrun -sdk iphoneos clang \
    -arch arm64 -isysroot "$SDK" -miphoneos-version-min=15.0 \
    -fobjc-arc -fsyntax-only -I app \
    app/main.m app/WECollect.m 2>&1 | head -80
  rc=${PIPESTATUS[0]}
  echo "syntax-check exit=$rc  （0 = 无语法错误）"
else
  echo "(跳过：无 SDK)"
fi

echo "===== 6. 产物清单 ====="
ls -la app 2>/dev/null
echo "===== 7. 结论 ====="
echo "把以上全部内容（尤其第 5 段的报错）复制回来即可。"
