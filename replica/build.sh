#!/bin/bash
# 构建 / 安装 ReplicaProbe
#
#   ./build.sh                      只编译 + 伪签名
#   ./build.sh --install            编译后 scp 到越狱机（默认 root@IP 从参数取）
#   ./build.sh --install root@1.2.3.4
#   ./build.sh --check              只看环境（等同 check_env.sh）
#   ./build.sh --ldid-ent ent.plist 用指定 entitlements 伪签名
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"

INSTALL_TARGET=""
DO_CHECK=0
ENT="ent.plist"
MIN=15.0

while [ $# -gt 0 ]; do
  case "$1" in
    --install) INSTALL_TARGET="${2:-}"; [ -n "$INSTALL_TARGET" ] || INSTALL_TARGET="root@127.0.0.1"; shift 2;;
    --check) DO_CHECK=1; shift;;
    --ldid-ent) ENT="$2"; shift 2;;
    *) echo "未知参数: $1"; exit 1;;
  esac
done

if [ "$DO_CHECK" = "1" ]; then exec bash "$HERE/check_env.sh"; fi

SDK="$(xcrun --sdk iphoneos --show-sdk-path 2>/dev/null || true)"
[ -n "$SDK" ] || { echo "[x] 没有 iOS SDK —— 请安装完整 Xcode"; exit 1; }

# ---- 按 SDK 版本自动选部署目标 ----
# Xcode 12（iOS 14 SDK）不允许 -miphoneos-version-min=15.0，自动降到 14.0。
# 在 iOS 15+ 设备上运行没有任何区别。
SDKVER="$(xcrun --sdk iphoneos --show-sdk-version 2>/dev/null || echo 0)"
SDKMAJOR="${SDKVER%%.*}"
case "$SDKMAJOR" in
  ''|*[!0-9]*) SDKMAJOR=0 ;;
esac
if [ "$SDKMAJOR" -ge 15 ]; then
  MIN=15.0
else
  MIN=14.0
  echo "[i] 检测到旧 SDK（iOS $SDKVER），部署目标自动设为 14.0（不影响在 iOS 15 上运行）"
fi
echo "[i] iOS SDK $SDKVER  部署目标 $MIN"

command -v ldid >/dev/null 2>&1 || echo "[!] 没找到 ldid，稍后只能产出未签名 .app（brew install ldid）"

APP="$HERE/build/ReplicaProbe.app"
rm -rf "$APP"; mkdir -p "$APP"

echo "[1/3] 编译…"
xcrun -sdk iphoneos clang -arch arm64 \
  -isysroot "$SDK" -miphoneos-version-min=$MIN \
  -fobjc-arc -O2 -Wall -I app \
  -framework UIKit -framework Foundation -framework Security \
  -o "$APP/ReplicaProbe" \
  app/main.m app/WECollect.m
rc=$?
if [ $rc -ne 0 ]; then
  echo "[x] 编译失败（exit=$rc）。把上面 20 行报错贴回来。"
  exit $rc
fi

cp app/Info.plist "$APP/Info.plist"

echo "[1.5/3] 编译命令行版 ReplicaProbeCLI…"
xcrun -sdk iphoneos clang -arch arm64 \
  -isysroot "$SDK" -miphoneos-version-min=$MIN \
  -fobjc-arc -O2 -Wall -I app \
  -framework UIKit -framework Foundation -framework Security \
  -o "$HERE/build/ReplicaProbeCLI" \
  app/cli.m app/WECollect.m
cli_rc=$?
if [ $cli_rc -ne 0 ]; then
  echo "[!] CLI 版编译失败（exit=$cli_rc），GUI 版仍会产出"
else
  echo "      build/ReplicaProbeCLI 就绪"
fi

if command -v ldid >/dev/null 2>&1; then
  echo "[2/3] 伪签名（越狱机可直跑）…"
  ldid -S"$ENT" "$APP/ReplicaProbe" || ldid -S "$APP/ReplicaProbe"
  [ -f "$HERE/build/ReplicaProbeCLI" ] && { ldid -S"$ENT" "$HERE/build/ReplicaProbeCLI" || ldid -S "$HERE/build/ReplicaProbeCLI"; }
else
  echo "[2/3] 跳过签名（未装 ldid）"
fi

echo "[3/3] 产物: $APP"
ls -la "$APP"

if [ -n "$INSTALL_TARGET" ]; then
  IP="${INSTALL_TARGET#*@}"
  echo "[+] 传到 $INSTALL_TARGET:/var/jb/Applications …"
  scp -r "$APP" "$INSTALL_TARGET:/var/jb/Applications/" || {
    echo "[!] scp 失败：确认 SSH 已开、root 密码（默认 alpine）、路径存在"
    exit 1
  }
  echo "[+] uicache …"
  ssh "$INSTALL_TARGET" 'uicache -a && echo ok' || {
    echo "[!] uicache 失败：试试 /var/jb/usr/bin/uicache -a"
  }
  echo "[+] 已完成。手机上打开 ReplicaProbe，先设置后端地址："
  echo "    ssh $INSTALL_TARGET \"defaults write com.lab.replicaprobe com.devicesign.baseURL http://<你的电脑IP>:8787\""
fi

cat <<'EOF'

后续：
  1) 手机与电脑同一 Wi-Fi
  2) 设置后端：defaults write com.lab.replicaprobe com.devicesign.baseURL http://<PC_IP>:8787
  3) 打开 App → 「采集并上传」→ 看板 http://127.0.0.1:8787/ 查上传记录
EOF
