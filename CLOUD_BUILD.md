# 云端编译（不用下 11GB Xcode）

> 适用：网络差、Xcode 下载老断、或者 Mac 太旧装不了新 Xcode。
> 原理：GitHub 提供免费的 **macOS 云主机**（已装好 Xcode），把代码推上去，它帮你编译，你只下载几 MB 的产物。

---

## 一、先回答：梯子关不关？

**关掉试试，大概率更快。** Apple 在国内有 CDN，`developer.apple.com` 的下载经常是"关梯子反而稳"。

判断方法：开关各下 30 秒，看进度条速度。

| 情况 | 建议 |
|---|---|
| 开梯子只有几百 KB/s、频繁断 | **关掉试** |
| 关掉后能到 2–5 MB/s | 就用关掉的状态下 |
| 两边都慢 | 走本文的云端编译 |

### 关键：**断了不要从头下**

`.xip` 用浏览器下载**不支持断点续传**，一断就白费。改用 `curl` 续传：

1. 浏览器里点下载，等它开始后**取消**
2. 打开 Chrome/Edge 的 `F12` → **Network** 面板 → 找到那个 `.xip` 请求
3. 右键 → **Copy → Copy link address**（地址形如 `https://download.developer.apple.com/.../Xcode_12.4.xip`）
4. 终端里跑：

```bash
cd ~/Downloads
curl -L -C - -O "<刚才复制的地址>"
```

**断了就再跑同一条命令**，`-C -` 会自动从断点接着下。

> 如果返回 403，说明需要登录 Cookie：
> 1. F12 → Network → 右键那个请求 → **Copy as cURL**
> 2. 粘到终端里，把结尾的 `-o xxx` 改成 `-C - -O`，再跑

---

## 二、更省事的办法：GitHub 云端编译

### 你需要

- 一个 GitHub 账号（免费注册）
- 装个 Git（`brew install git`，或 Xcode 命令行工具自带）

### 步骤

**1) 建一个空仓库**

打开 https://github.com/new
- Repository name：`IOS`（已建好可跳过这步）
- 选 **Private**（私有）
- 不要勾 README / .gitignore（勾了也能推，见下面 ⚠️）
- 点 **Create repository**

> `git remote add` **不会**创建仓库，它只在本地记一条远程地址。仓库必须先在网页上建好。

**2) 把编译包推上去**

> 假设仓库是 `https://github.com/vorsidao-afk/IOS`
> ⚠️ 必须在**解压后的 `IOS-compile` 目录里**执行，`ls -a` 应看到 `replica/` 和 `.github/`

```bash
# 1. 进入解压目录（不能进错层）
cd ~/Downloads/IOS-compile
ls -a
# 必须看到：.  ..  .github  CLOUD_BUILD.md  MAC_SETUP.md  replica

# 2. 初始化并提交
git init
git add -A
git status                 # 确认列出 .github/ 和 replica/ 下的文件
git commit -m "init"

# 3. 登记远程并推送
git branch -M main
git remote add origin https://github.com/vorsidao-afk/IOS.git
git push -u origin main
```

> 如果建仓库时勾了 README / .gitignore，远端已有提交，push 会被拒：
> 用 `git push -u origin main -f` 强制覆盖（反正是新仓库）。

**关于登录**：GitHub 从 2021 年起**不接受账号密码**，必须用 Personal Access Token：

1. https://github.com/settings/tokens → **Generate new token (classic)**
2. Note 随便填，Expiration 选 30 days，**勾选 `repo`**
3. 生成后立刻复制（只显示一次）
4. `git push` 提示时：
   - `Username`：`vorsidao-afk`
   - `Password`：**粘贴那串 token**（不是登录密码）

**3) 触发编译**

推上去后会自动开始（workflow 里有 `on: push`）。也可以手动：
仓库页 → **Actions** → 左边 `build-ios` → 右边 **Run workflow**

**4) 下载产物**

等 2–3 分钟，Actions 里那个任务变绿 → 点进去 → 页面底部 **Artifacts** → 下载 `ReplicaProbe`

得到一个 `ReplicaProbe.app.zip`（几十 KB）。

**5) 装到手机**

解压出 `ReplicaProbe.app`，然后：

```bash
scp -r ReplicaProbe.app root@<手机IP>:/var/jb/Applications/
ssh root@<手机IP> '/var/jb/usr/bin/uicache -a'
```

（手机要先越狱，SSH 密码 `alpine`）

---

## 三、云端编译 vs 本地编译

| | 云端（GitHub Actions） | 本地（Xcode） |
|---|---|---|
| 要下 Xcode 吗 | ❌ **不用** | ✅ 11 GB |
| Mac 版本要求 | 无（浏览器就行） | Catalina 只能 Xcode 12.4 |
| 首次耗时 | 推代码 5 分钟 + 编译 3 分钟 | 下载 1–3 小时 |
| 之后每次 | 改完 push 就自动编 | 秒级 |
| 适合 | **网络差 / Mac 旧** | 长期开发 |

**你现在的情况，云端明显更划算。**

---

## 四、免费额度够不够

GitHub Actions 私有仓库：**每月 2000 分钟免费**。
一次编译约 **2–3 分钟** → 大约能编 **600 次**。完全够用。

> 公开仓库则完全不限时。但这个项目建议设成私有。

---

## 五、常见问题

| 现象 | 原因 | 解决 |
|---|---|---|
| Actions 里没有 workflow | `.github/workflows/` 没推上去 | `git ls-files \| grep github` 确认；注意以 `.` 开头的目录要 `git add -A` |
| 报 `No such file: replica/build.sh` | 目录结构不对 | 仓库根目录下必须直接有 `replica/` |
| `ldid: command not found` | brew 没装成 | workflow 里已 `brew install ldid`，看日志 |
| 编译通过但没 artifact | 上传步骤失败 | 看日志最后几步 |
| push 要密码一直失败 | GitHub 不再支持密码 | 用 Personal Access Token |

---

## 六、和本地编译的关系

两者不冲突：

- **先用云端**把 `.app` 跑出来、把 L2 测试做完
- 以后网络好了、或升级了 macOS，再装 Xcode 做本地开发

`build.sh` 两边都能用：云端 runner 是 Xcode 15+（iOS 17/18 SDK），本地 Xcode 12.4 是 iOS 14.4 SDK——脚本会自动适配部署目标。
