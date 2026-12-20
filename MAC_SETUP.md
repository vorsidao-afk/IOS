# Mac 上要准备的全部东西（照着做，一条不漏）

> 目标：在这台 Mac 上完成两件事
> **A. 编译出 `ReplicaProbe.app`**（复刻包）
> **B. 装好 palera1n**（给 iPhone X 越狱用）
>
> Mac 只干这两件事。**不需要 Python、不需要 Node、不需要跑后端**——那些都在 Windows 上。

---

## 0. 前置：把项目拷到 Mac

从 Windows 把整个 `C:\Users\Administrator\Desktop\IOS` 拷到 Mac，比如放到桌面：

```
~/Desktop/IOS/
```

**可以跳过的大文件**（省时间，不影响编译）：

| 跳过 | 原因 |
|---|---|
| `ext/`（19 MB） | 样本解包，编译不需要 |
| `app.ipa`（12 MB） | 样本本体，编译不需要 |
| `dist/`（12 MB） | 改过的包 |
| `analysis/`（900 KB） | 反汇编脚本 |
| `pylibs/`（capstone） | Windows 上的分析工具 |

**必须带的**：

```
replica/            ← 编译用（最重要）
backend/            ← 可选，Mac 上不跑
lab/certs/          ← 可选
```

最简单：只拷 `replica/` 一个目录过去也行。

**验证拷对了**：Mac 上执行

```bash
ls ~/Desktop/IOS/replica/app/
# 应看到：Info.plist  WECollect.h  WECollect.m  main.m
```

---

## 1. 装 Xcode（必须完整版，约 10 GB）

### 1.1 从 App Store 装

1. 打开 **App Store**
2. 搜索 **Xcode**
3. 点「获取 / 安装」（下载 7–10 GB，慢慢等）
4. 装完**必须先打开一次 Xcode**，同意许可协议，等它装完「Installing components…」

> ⚠️ 只用 `xcode-select --install` 装的命令行工具**不够**，编译 iOS App 必须要完整 Xcode。

### 1.2 指向 Xcode 并接受协议

```bash
sudo xcode-select -s /Applications/Xcode.app/Contents/Developer
sudo xcodebuild -license accept
```

### 1.3 验证

```bash
xcode-select -p
xcrun --sdk iphoneos --show-sdk-path
```

**成功标志**：

```
/Applications/Xcode.app/Contents/Developer
/Applications/Xcode.app/Contents/Developer/Platforms/iPhoneOS.platform/Developer/SDKs/iPhoneOS26.x.sdk
```

第二条能打印出路径 = iOS SDK 就位。

**如果第二条报错 `unable to find utility "xcodebuild"`**：
→ Xcode 没装完，或装在别的位置。用 `ls /Applications | grep -i xcode` 确认实际路径。

**如果 SDK 路径存在但编译时缺组件**：
→ 打开 Xcode → Settings → Platforms → 点 `+` 下载 iOS 平台。

### 1.4 如果你的 Mac 是 2017 款或更早（macOS 最高 13 Ventura）

2017 款 MacBook Pro **不能**装 macOS 14 / 15 / 26，所以**装不了最新 Xcode**。两条路选一：

| 路线 | 系统 | Xcode | 说明 |
|---|---|---|---|
| **A（最快）** | 保持 10.15.7 Catalina | **Xcode 12.4** | 从 [developer.apple.com/download/all](https://developer.apple.com/download/all/?q=Xcode%2012.4) 下（App Store 没有旧版），iOS 14.4 SDK |
| **B（推荐）** | 升到 **13 Ventura**（2017 款的最后一个） | **Xcode 15.x** | 需要备份 + 40 GB 空间，升级后一劳永逸 |

> `build.sh` 会**自动检测 SDK 版本**：SDK < 15 时把部署目标降到 14.0（在 iOS 15 设备上跑起来没有任何区别），你不用手动改。

---

## 2. 装 Homebrew（如果没有）

```bash
brew --version
```

有版本号 → 跳过本节。
报 `command not found` → 装：

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

装完按提示执行它输出的两行 `echo` + `eval` 命令（Apple Silicon 和 Intel 不一样，照抄终端提示即可）。

验证：

```bash
brew --version
```

---

## 3. 装 ldid（伪签名工具）

```bash
brew install ldid
ldid -h
```

**成功标志**：`ldid -h` 打印出一堆用法说明。

> 这是给越狱机用的"假签名"。**不需要 Apple 开发者账号，不需要任何证书。**

---

## 4. 装 palera1n（给 iPhone X 越狱用）

```bash
sudo /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/palera1n/palera1n/main/palera1n.sh)"
```

装完验证：

```bash
palera1n --version
```

**成功标志**：打印版本号（如 `2.0.0`）。

**如果报 `command not found`**：
脚本可能装到了 `/usr/local/bin` 但你 PATH 没包含。试试：

```bash
/usr/local/bin/palera1n --version
# 或
ls -la /usr/local/bin/palera1n
```

---

## 5. 跑环境诊断（**这一步的输出请发给我**）

```bash
cd ~/Desktop/IOS/replica
bash check_env.sh
```

它会打印 7 段：

```
===== 1. 系统 =====
===== 2. 工具链 =====      ← clang / ldid / codesign 是否齐
===== 3. iOS SDK =====      ← SDK 路径
===== 4. 签名身份 =====
===== 5. 源码语法检查 =====  ← 最重要
===== 6. 产物清单 =====
===== 7. 结论 =====
```

**我需要的是第 5 段**。看最后一行：

```
syntax-check exit=0  （0 = 无语法错误）
```

- `exit=0` → 直接进第 6 步
- `exit≠0` → 把第 5 段从 `===== 5.` 到 `syntax-check exit=` 之间的**全部内容**复制给我

---

## 6. 编译复刻包

```bash
cd ~/Desktop/IOS/replica
./build.sh
```

**成功标志**：

```
[1/3] 编译…
[2/3] 伪签名（越狱机可直跑）…
[3/3] 产物: /Users/你/Desktop/IOS/replica/build/ReplicaProbe.app
```

**如果报错 `Permission denied`**：

```bash
chmod +x build.sh check_env.sh
./build.sh
```

---

## 7. 先别装——越狱完再装

编译出 `.app` 就**先停在这**。装到手机要等 iPhone X 越狱完成（那一步在 `STEP_BY_STEP.md` 阶段 2 / `P1_JAILBREAK.md` §八）。

越狱完了再回来执行：

```bash
cd ~/Desktop/IOS/replica
./build.sh --install root@<iPhone的IP>
# SSH 密码：alpine
```

---

## 一页速查（复制粘贴版）

```bash
# ===== 1. Xcode =====
# 先手动打开 App Store 装 Xcode，打开一次同意协议
sudo xcode-select -s /Applications/Xcode.app/Contents/Developer
sudo xcodebuild -license accept
xcrun --sdk iphoneos --show-sdk-path     # 必须打印出路径

# ===== 2. Homebrew（已有则跳过）=====
brew --version || /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# ===== 3. ldid =====
brew install ldid && ldid -h | head -3

# ===== 4. palera1n =====
sudo /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/palera1n/palera1n/main/palera1n.sh)"
palera1n --version

# ===== 5. 诊断（把这步输出发我）=====
cd ~/Desktop/IOS/replica
chmod +x build.sh check_env.sh
bash check_env.sh

# ===== 6. 编译 =====
./build.sh

# ===== 7. 越狱后装机 =====
# ./build.sh --install root@<手机IP>
```

---

## 常见卡点对照

| 现象 | 原因 | 解决 |
|---|---|---|
| `xcodebuild: error: tool 'xcodebuild' requires Xcode` | 只装了命令行工具 | 装完整 Xcode，跑 `xcode-select -s` |
| `xcrun: error: unable to find utility "xcodebuild"` | Xcode 没装完 / 路径不对 | `ls /Applications \| grep -i xcode` 确认真实路径 |
| `SDK 路径为空` | 缺 iOS 平台组件 | Xcode → Settings → Platforms → 下载 |
| `ldid: command not found` | brew 没装成 | 先 `brew --version` 确认 |
| `palera1n: command not found` | PATH 问题 | 用 `/usr/local/bin/palera1n` 全路径 |
| `./build.sh: Permission denied` | 没执行权限 | `chmod +x build.sh` |
| `clang: error: no such file or directory: 'app/main.m'` | 不在 replica 目录下 | `cd ~/Desktop/IOS/replica` 再跑 |
| 编译报一堆 ObjC 错误 | 需要我按报错修 | 把第 5 段输出发我 |

---

## Mac 上**不需要**做的事（省你时间）

| 不需要 | 为什么 |
|---|---|
| Apple 开发者账号 | 越狱机用 `ldid` 假签名，不需要证书 |
| 登 Apple ID 到 Xcode | 同上 |
| 装 Python / Node | 后端和抓包器都在 Windows 上跑 |
| 装 CocoaPods / Carthage | 项目零第三方依赖 |
| 跑 `backend/server.py` | Windows 那边跑 |
| 跑 `lab/dns_sink.py` | Windows 那边跑（而且 Mac 上 53 端口常被 mDNSResponder 占用） |

---

## 完成后告诉我这三件事

1. `xcrun --sdk iphoneos --show-sdk-path` 打印的路径
2. `palera1n --version` 的版本号
3. `check_env.sh` 第 5 段的输出（或 `exit=0`）

这三样齐了，你就能进越狱环节。
