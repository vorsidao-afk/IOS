# ReplicaProbe —— 清洁室复刻骨架

一个**不含任何漏洞利用代码**的最小实现：把样本的数据面（采集 → 打包 → 上传）用同样协议重写一遍，用来验证"它到底怎么工作"，也给"复刻一个能跑通的 IPA"提供起点。

配套文档：[TECH_CORE.md](TECH_CORE.md)（技术拆解：它牛在哪）。

---

## 它能做什么

| 能力 | 未越狱 | 越狱 | 对应样本模块 |
|---|---|---|---|
| 枚举自己 group 的钥匙串（SecItem） | ✅ | ✅ | C1 |
| 拷 `keychain-2.db` | ❌（无权限） | ✅ | C2 |
| 遍历所有 App 容器、命中钱包文件名 | ❌ | ✅ | D5 / C5 |
| 枚举已装 App（bundle id + 名字 + 可执行文件 hash） | ❌ | ✅ | E2 |
| 打 zip（store-only，自带 CRC32） | ✅ | ✅ | C7 |
| multipart 直传 + HMAC-SHA256 签名 | ✅ | ✅ | G1 / G2 |
| **解 class key（AKS）** | ❌ | ❌（需内核原语） | C3 |
| **跨 App 读 keychain（RemoteCall）** | ❌ | ⚠️（用越狱环境的 securityd 工具等价实现） | C1 |

> 换句话说：**越狱机上能跑通 80% 的"业务面"**；剩下 20%（AKS 解包 + 远程调用）需要内核漏洞，那是另一门手艺。

---

## 先跑环境诊断（macOS）

```bash
cd replica && bash check_env.sh
```

它只做只读检查 + `clang -fsyntax-only`（不产物、不签名），把输出贴回来就能定位所有编译问题。

## 构建（macOS）

不依赖 Theos，只要 Xcode 命令行工具 + `ldid`：

```bash
brew install ldid
cd replica && ./build.sh
# 产物：build/ReplicaProbe.app
```

或 Theos：

```bash
export THEOS=/opt/theos
cd replica && make package install
```

## 安装（越狱设备）

```bash
scp -r build/ReplicaProbe.app root@<iphone-ip>:/Applications/
ssh root@<iphone-ip> 'uicache -a'
```

## 指向本地后端

骨架读的是和样本**同一个键**：`com.devicesign.baseURL`。

```bash
ssh root@<iphone-ip> "defaults write com.lab.replicaprobe com.devicesign.baseURL http://192.168.2.15:8787"
```

（或者用 Filza 改 `/var/mobile/Containers/Data/Application/<uuid>/Library/Preferences/com.lab.replicaprobe.plist`）

不改的话默认走 `http://127.0.0.1:8787`（设备上等于连不上，方便你确认"没配就不外发"）。

## 看结果

- 后端看板：`http://192.168.2.15:8787/`（token `dev-token`）→ 上传记录 / 相册 / 应用清单 / 日志
- 若走了 lab 的 DNS 劫持：原始抓包在 `lab/capture.jsonl`

---

## 代码结构

```
replica/
├─ app/
│  ├─ main.m          一个按钮 + 日志框
│  ├─ WECollect.m     采集/打包/上传全部在这里
│  ├─ WECollect.h
│  └─ Info.plist      com.lab.replicaprobe, ATS 全开, 后台音频
├─ ent.plist          ldid 用（platform-application / no-container / 绝对路径例外）
├─ build.sh           xcrun clang + ldid + 打包
└─ Makefile           Theos 版本
```

`WECollect.m` 里几个关键点，都是照着样本反汇编写的：

1. **白名单**：`seed.seco`、`tronlinkdata.sqlite`、`bitkeep.db`、`persist-keyringcontroller`… 和 `_WEWalk`(0xb314) 的表一致。
2. **容器根目录**：`/private/var/mobile/Containers/Data/Application` + `Shared/AppGroup`（对应 MHA 的 C2/C7）。
3. **zip**：store-only 自实现（不需要 libzip），因为样本也是"能压就压、压不动就塞"，且 store-only 最稳。
4. **上传**：`POST /api/v2/uploads`，`multipart/form-data`，`boundary=----WExt…`，头带 `X-Agent-Code` / `X-Brand` / `X-Signature-Version` / `X-Signature`（HMAC-SHA256）——和 `_WESendSignedSync`(0xf640) 的形状一致。
5. **base URL 来源**：`NSUserDefaults` 的 `com.devicesign.baseURL`（样本里由 `libDeviceSign` 捕获，键名就是从二进制里读出来的）。

---

## 想再往前一步（P2：无越狱也要能读别人的容器）

需要三样东西，按依赖顺序：

1. **内核读写**：接 `libkfd`（kfd 的洞在 iOS ≤17.0.1 有效），拿到 `kread64/kwrite64`；
2. **偏移解析**：用 `libxpf` 扫 kernelcache，把 `proc`/`task`/`ucred`/`sandbox` 的偏移落到表里（样本是 `_resolvekernoffsets` 0x2ae3c）；
3. **远程调用**：自己写一个简化版 RemoteCall ——
   `mach_vm_allocate` 在目标进程造栈 → 写参 → `thread_set_state` 改 PC/SP → 在 arm64e 上还要现场做 PAC 签名（这是 `_remotepac` 0x19fb0 那套）。
   只要能把 `dlopen` + `dlsym` + `objc_msgSend` 跑通，你就能在 `securityd` 里直接调 `SecItemCopyMatching`。

工程量参考：**第 1 步 2 天，第 2 步 1 周，第 3 步 3–4 周**（PAC 部分最耗时，且没有现成开源可抄）。

---

## 复刻完成度（对照原包）

> 结论：**不是"完整复刻"**。已完成的是「数据面骨架 + 越狱环境下可跑的采集/上传」；
> 内核漏洞、AKS 解密、RemoteCall 这些"大脑"没有实现。

| 能力 | 原包 | 复刻包现状 | 跑起来的前提 |
|---|---|---|---|
| 收集自己的钥匙串项（SecItem） | 有（更强，能读别组） | ✅ 有（只能读自己有权限的组） | 任意环境 |
| 枚举已装 App（bundle id/名字/hash） | ✅ | ✅ | 越狱（读 `/var/containers/Bundle/Application`） |
| 遍历容器 + 钱包文件白名单 | ✅ | ✅（单次枚举 + 白名单） | 越狱（root 读别家容器） |
| 拷 `keychain-2.db` | ✅ | ✅（能读就拷） | 越狱 |
| 备忘录 / Telegram 文件 | ✅ | ✅（白名单已含 notestore.sqlite / db_sqlite，大小写不敏感） | 越狱 |
| zip + multipart 上传 + HMAC 签名 | ✅ | ✅（自写 store-only zip / multi-part / CCHmac） | 任意环境 |
| 相册 | ✅（绕 TCC） | ✅ 直读 DCIM（上限 200 张 / 80MB） | 越狱 |
| 分片上传 | ✅ | ✅ ≥4MB 自动分片（init → PUT chunk → finish + 整体 sha256） | 任意环境 |
| **AKS 解 class key** | ✅（`IOConnectCallMethod 0xB` 等） | ❌ | 需要内核读写 |
| **RemoteCall + PAC 远程签名** | ✅（能进 securityd 调 SecItem） | ❌ | 需要内核读写 |
| **kfd / DarkSword 内核漏洞** | ✅（自己越狱） | ❌（不包含任何利用代码） | 需要漏洞研究 |
| **MHA 容器租借（读任意 App 的钥匙串）** | ✅ | ❌ | 需要越狱 + MHA |
| **相册绕过 TCC** | ✅（MediaAnalysis XPC） | ❌ | 需要内核/沙盒逃逸 |
| DeviceSign 注册/AppAttest | ✅ | ❌（复刻版不联网注册，直传） | — |
| 反取证（patch-if-unchanged / 备份回滚） | ✅ | ❌ | — |
| 伪装界面 / 品牌配置 | ✅ | ❌（白底日志 UI） | — |

**要"测试复刻包"能测到的分档：**

| 档 | 设备要求 | 复刻包能验证什么 |
|---|---|---|
| L1 协议层 | 无需越狱（任意 iPhone 或模拟器思路） | 页面、上传协议、zip 结构、HMAC、看板入库 |
| L2 越狱采集 | **已越狱**（iPhone X / palera1n 之类） | 容器遍历、`keychain-2.db`、App 清单 → 完整"采集→上传→看板"链路 |
| L3 原包同款 | 需重写内核漏洞 + RemoteCall | **当前不具备**；要做需按 `REMOTE_CALL.md` / `DARKSWORD.md` 再投入数周 |

**L2 代码已完成，待编译验证**：容器遍历、keychain-2.db、App 清单、备忘录/Telegram 文件、DCIM 相册、分片上传。

**下一阶段目标（按本次需求）**：把复刻包做到 **L2** ——越狱环境里能真实地"读容器 + 拷库 + 上传"，并在看板看到结果。
L3 不在本次交付范围（要重写漏洞利用链，等于重新开发一套越狱）。

---

## 边界

- 这个骨架**只采集本机、只上传到你自己的后端**，没有漏洞利用、没有远程控制、没有伪装界面。
- 在真机上跑之前，确认那是**没有资产**的测试机；一旦接上越狱环境，它读到的就是你手机上的真实数据。
