# P1 落地：用 iPhone X 跑复刻版（读真实容器）

> **当前状态（已更新）**
> - **iPhone X / iOS 15.5 / A11 / 激活锁已解** → ✅ **主测试机，可以开工**
> - iPhone 7 / 能进桌面 / Apple ID 密码找不回 → 备用（有激活锁风险，越狱后别恢复）
> - iPhone 13 / iOS 18.7.8 → 不参与（超出 LARA 与越狱支持范围）

> **你的机器（已确认）**
> - **iPhone X / iOS 15.5 / A11** → ✅ palera1n **rootless** 完全支持，P1 就它
> - **iPhone 13 / iOS 18.7.8 / A15** → ❌ 无公开越狱（Dopamine 只到 16.6.1），它只当"干净观察机"
>
> 另外：iOS 15.5 正好落在样本 `legacy1516`（kfd）那套链的覆盖区间里——
> 也就是说这台机器**也是观察"原包完整行为"的最佳目标**（详见 §八 的顺序安排）。

> 结论先说：**iPhone X（A11 / checkm8）是 P1 的理想设备**，不需要企业证书，也不需要开发者账号。
> iPhone 13（A15）则看系统版本：≤16.6.1 可 Dopamine，17 以上目前无公开越狱。

---

## 一、两台机器的分工

| 设备 | 芯片 | 最高系统 | 越狱可行性 | 建议角色 |
|---|---|---|---|---|
| **iPhone X** | A11 | iOS 16.7.x | ✅ **checkm8 硬件漏洞**，永久有效（palera1n） | 备用复刻测试机（你的这台有激活锁，不建议动） |
| **iPhone 7 / 7 Plus** | A10 | iOS 15.8.x | ✅ **checkm8**，palera1n rootless（需 iOS ≥15.0）；≤14.8.1 用 checkra1n | **P1 复刻版测试机（新找到的，推荐）** |
| **iPhone 13** | A15 | iOS 26.x | ⚠️ 只有 ≤16.6.1 能 Dopamine；17+ 无 | 日常机：全程不碰 |

> 注意：iPhone X 的 A11 只到 iOS 16.7，而样本的 `MinimumOSVersion = 15.0`，所以它能跑样本；但我们的 P1 不跑样本，跑的是 `replica/`（自己的 App），越狱后拿权限读容器。

---

## 二、iPhone X 越狱（palera1n，半绑定）

> 「半绑定」= 重启后要重新越狱一次，但越狱环境本身不丢。够做测试。

### 准备（Mac 上操作）

```bash
# 1) 装 palera1n（macOS）
sudo /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/palera1n/palera1n/main/palera1n.sh)"

# 2) 手机：设置 → 关闭「查找我的 iPhone」；备份一次（会被刷）
# 3) 数据线连 Mac，手机进入 DFU：
#    音量+ → 音量- → 长按电源 5 秒 → 继续按住电源 + 按住音量- 5 秒 → 松开电源、继续按住音量- 10 秒
# 4) 执行：rootless 模式（推荐，不破坏系统分区）
palera1n -l          # rootless
# 需要读写 /var 老路径时用 -f（rootful，会建 fakefs，风险更高）
```

越狱完成后：

- 桌面出现 **palera1n loader**，点开装 **OpenSSH**、**Filza**、**NewTerm**（都从 loader 里装）
- 默认 root 密码：`alpine`
- 验证：`ssh root@<手机IP>` 能进，且 `which uicache` 有输出

### 关键路径（rootless）

```
/var/jb/Applications/          ← 我们自己的 App 放这里
/var/jb/usr/bin/uicache        ← 刷新图标缓存
/var/jb/usr/bin/ldid          ← 伪签名（Filza/NewTerm 装好后一般自带）
```

---

## 三、把 replica 装上去（两条路）

### 路线 A：Mac 编译 + scp（推荐）

```bash
cd replica
bash check_env.sh                     # 先看工具链/SDK/语法
./build.sh                            # 出 build/ReplicaProbe.app
./build.sh --install root@192.168.x.x # 自动 scp 到 /var/jb/Applications 并 uicache
```

`build.sh --install` 做的是：

```bash
scp -r build/ReplicaProbe.app root@$IP:/var/jb/Applications/
ssh root@$IP 'uicache -a && echo done'
```

### 路线 B：Filza 手动

1. Mac 上把 `build/ReplicaProbe.app` 打包成 zip，AirDrop/网盘传到手机；
2. Filza 解压，把 `.app` 拖到 `/var/jb/Applications/`；
3. NewTerm 里执行 `uicache -a`。

---

## 四、让它指向你电脑上的后端

App 读的键和样本一致（`com.devicesign.baseURL`）：

```bash
ssh root@<iphone-x-ip> "defaults write com.lab.replicaprobe com.devicesign.baseURL http://192.168.2.15:8787"
```

或者 Filza 改：

```
/var/mobile/Containers/Data/Application/<uuid>/Library/Preferences/com.lab.replicaprobe.plist
```

不设的话默认 `http://127.0.0.1:8787`（手机上等于连不上）——这是刻意的，防止误发。

---

## 五、验证（一条链走完）

1. 电脑：`start_lab.cmd`（后端 + 抓包器起来）
2. 手机：打开 **ReplicaProbe** → 点「采集并上传」
3. 期望在 App 里看到日志：
   ```
   keychain genp -> N 条
   keychain-2.db -> xxxxx 字节（越狱下才读得到）
   容器命中文件: N 个
   上传结果: status=200
   ```
4. 电脑看板 `http://127.0.0.1:8787/`：
   - **上传记录** 出现 `wallet_replica.zip`
   - **钱包取证** 有 `replica` 品牌条目（占位内容）
   - **应用清单** 有真机上的 App
5. 想看包体：抓包页 → 或直接 `lab/bodies`（走劫持时）/`backend/data/blobs`（直连时）

> 越狱机直连后端时**不经过**抓包器，`lab/bodies` 不会有东西——那是给"原包走劫持"用的。两条链不要混。

---

## 六、做不到的部分（诚实清单）

| 想做的 | 越狱后能吗 | 说明 |
|---|---|---|
| 读 `/private/var/Keychains/keychain-2.db` | ✅ | root 权限直接读 |
| 遍历别人的 App 容器 | ✅ | root 权限 + 容器路径 |
| 调 `SecItemCopyMatching` 读**别人**的钥匙串 | ⚠️ | 需要目标 App 的 keychain group；越狱下可 `ldid` 换 entitlements，或直接读 db |
| 解 class key（AKS） | ❌ | 需要内核原语（kfd/DarkSword），越狱环境不给 App 用 |
| 相册绕过 TCC | ❌ | 那是 MediaAnalysis XPC 的洞，我们没有 |

所以 P1 能验证的是：**采集 → 打包 → 上传 → 看板**这条业务链，附带"读整库 keychain-2.db"和"遍历容器"两个越狱能力。

---

## 七、安全底线

- iPhone X 会被**改写系统分区**（rootless 也会留下痕迹），做完建议 DFU 恢复一次
- 测试机**不要登录 Apple ID、不要插主力 SIM、不要装钱包**
- 越狱机会暴露 SSH（`alpine` 弱密码），只在可信局域网里开，测完关掉


---

## 八、你这台 iPhone X（iOS 15.5）的确切步骤

> ### ⚠️ 血泪教训：替换二进制必须换 inode
>
> iOS 会**按文件 inode 缓存代码签名**。如果直接 `cp` 覆盖同名文件（inode 不变），
> 新二进制一执行就被 **`Killed: 9`（SIGKILL）**，而且**不产生任何崩溃日志**——
> 看起来就像"签名坏了"，其实是缓存里还是旧的 cdhash。
>
> **实测对照**：
> ```
> cp  新文件 /var/jb/usr/bin/ReplicaProbeCLI        → Killed: 9   ❌
> rm -f /var/jb/usr/bin/ReplicaProbeCLI2 && cp ...  → 正常启动    ✅
> ```
>
> **正确做法**（任选）：
> ```sh
> # 方式一：先删再拷（新 inode）
> rm -f  /var/jb/usr/bin/xxx && cp /tmp/xxx /var/jb/usr/bin/xxx && chmod 755 /var/jb/usr/bin/xxx
> # 方式二：每次都换新文件名
> cp /tmp/xxx /var/jb/usr/bin/xxx_v2
> ```
> 装 GUI 应用同理：`rm -rf` 整个 `.app` 再拷，别在原地覆盖。

> **实测反馈（2026-12-21）**：macOS 10.15.7 Catalina 上 palera1n **v2.4 可正常启动**
> 但输出显示 `Build options: ROOTFUL` —— 该二进制**只含 rootful 模式**。
>
> 两种模式的差别（务必先看）：

| | rootless（`-l`） | rootful（`-f`） |
|---|---|---|
| 装 App 的路径 | `/var/jb/Applications/` | **`/Applications/`** |
| uicache | `/var/jb/usr/bin/uicache` | `/usr/bin/uicache` |
| 需要额外空间 | 很少 | **设备上 2–4 GB 空闲（建 fakefs）** |
| 对系统卷 | 不碰 | 建虚拟根，改动更大 |

### 8.1 为什么是 palera1n rootless

| 方案 | 支持 iOS 15.5 + A11？ | 说明 |
|---|---|---|
| **palera1n `-l`（rootless）** | ✅ | 推荐：只在 `/var/jb` 放东西，不碰系统卷 |
| palera1n `-f`（rootful） | ✅ | 会建 fakefs（占 1–3 GB），出问题更难救 |
| checkra1n | ❌ | 只到 iOS 14.8.1 |
| Dopamine | ❌ | 只支持 A12–A15（arm64e），A11 是 arm64 |

> **如果 `--help` 里没有 `--rootless`**，就用 `-f`，并按上表把安装路径换成 `/Applications/`。

### 8.2 命令（Mac 上）

```bash
# 1) 安装
sudo /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/palera1n/palera1n/main/palera1n.sh)"

# 2) 手机：设置 → 关闭「查找我的 iPhone」；先备份
# 3) 进 DFU（iPhone X 的顺序）：
#    音量+ → 音量- → 长按电源键 5 秒 → 不松电源再按住音量- 5 秒 → 松电源、继续按音量- 10 秒
#    屏幕全黑 = 已进 DFU

# 4) 越狱（rootless）
palera1n -l

# 5) 手机会重启并出现 palera1n loader → 打开 → 装 Sileo / OpenSSH / Filza / NewTerm
#    SSH：ssh root@<手机IP>   密码 alpine
```

验证：
```bash
ssh root@<iphone-x-ip> 'uname -a; ls -d /var/jb; which uicache'
```

### 8.3 装复刻版

```bash
cd replica
bash check_env.sh
./build.sh --install root@<iphone-x-ip>
# 或手动：scp -r build/ReplicaProbe.app root@IP:/var/jb/Applications/ && ssh root@IP 'uicache -a'
```

设后端：
```bash
ssh root@<iphone-x-ip> "defaults write com.lab.replicaprobe com.devicesign.baseURL http://192.168.2.15:8787"
```

### 8.4 顺序建议（避免角色冲突）

iPhone X 只有一台，但要做两件事，**必须串行 + 中间恢复**：

| 步 | 做什么 | 结束状态 |
|---|---|---|
| 1 | 电脑上跑 `start_lab.cmd`，先看产品（路径 A） | 无需手机 |
| 2 | iPhone X 越狱 → 装 replica → 验证路径 C（读容器+上传） | 越狱状态 |
| 3 | **DFU 恢复**（回到干净 iOS 15.5） | 官方系统 |
| 4 | 装**原包**观察真实行为（路径 B：dns_sink 抓包 + 看板） | 官方系统 + 恶意 App |
| 5 | 再 **DFU 恢复**，抹掉一切 | 交付状态 |

> 为什么第 4 步用 iPhone X 而不是 iPhone 13：iOS 15.5 命中样本的 `legacy1516`（kfd）链，**能看到最完整的日志与行为**；iPhone 13 在 18.7.8 上走 darksword，且 `iOS18 设备端 SFAC 会黑屏` → 会退化成"只上传密文"，你能观察到的细节少一半。
> 而且 iPhone 13 是你的日常机，不该碰恶意包。

---

## 九、如果测试机是 iPhone 7 / 7 Plus

**可以用，而且更适合**（反正它最高只到 iOS 15.8.x，正好落在 L2 要的 15.x 区间）。

### 9.1 先确认三件事（都在手机上）

1. `设置 → 通用 → 关于本机` → **版本**：必须是 **15.0 或更高**（iPhone 7 最高 15.8.x）
   - 若 ≤ 14.8.1：用 **checkra1n**（支持 A10 到 14.8.1）
   - 若是 15.x：用 **palera1n -l**
2. `设置 → 顶部你的名字 → 查找 → 查找我的 iPhone` → 是否关闭
   - 开着且账号找不回 → 同 iPhone X 的问题：**不要恢复**，但 jailbreak 本身不需要 Apple ID
3. 有没有设**锁屏密码**——palera1n 建议先关掉密码（或至少记住），部分步骤需要

### 9.2 与 iPhone X 的区别只有一个：DFU 手法不同

iPhone 7 是**电源 + 音量-**（不是音量+/-/电源 三键）：

```
① 关机
② 插数据线连 Mac
③ 按住「电源 + 音量-」10 秒
④ 松开「电源」，继续按住「音量-」5 秒
⑤ 屏幕保持全黑 = 已进 DFU
```

其余步骤与 §八 相同：`palera1n -l` → loader 装 Sileo/OpenSSH/Filza → `./build.sh --install root@<IP>`。

### 9.3 兼容性

- 复刻包是 `arm64`，iPhone 7（A10，arm64）**能跑**，最低系统 15.0 也够
- A10 只有 2GB 内存，但复刻包很轻（只读文件 + 打 zip），没问题
- 越狱后 `SSH` 密码仍是 `alpine`

### 9.4 本次测试只需要复刻包，不需要原包

按你确认的需求：**测试对象是 `replica/`**。所以 §八 表格里的第 4、5 步（装原包 / 观察攻击行为）**不需要做**——越狱 → 装复刻版 → 验证采集上传 → 结束。
