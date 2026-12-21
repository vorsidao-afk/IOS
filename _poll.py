import subprocess, json, time, sys, os
import requests, urllib3
urllib3.disable_warnings()

# 从 Git 凭据管理器取出 token（用于查询自己的私有仓库）
inp = "protocol=https\nhost=github.com\n\n"
try:
    out = subprocess.run(["C:\\Program Files\\Git\\cmd\\git.exe","credential","fill"],
                         input=inp.encode(), capture_output=True, timeout=20).stdout.decode()
except Exception as e:
    print("取凭据失败:", e); sys.exit(1)
tok = ""
for line in out.splitlines():
    if line.startswith("password="): tok = line.split("=",1)[1].strip()
print("token 获取:", "成功" if tok else "失败", "(长度 %d)" % len(tok))
if not tok: sys.exit(1)

H = {"Authorization": "Bearer " + tok, "Accept": "application/vnd.github+json"}
R = "https://api.github.com/repos/vorsidao-afk/IOS"
r = requests.get(R + "/actions/runs?per_page=3", headers=H, timeout=20)
print("查询 runs:", r.status_code)
if r.status_code != 200:
    print(r.text[:300]); sys.exit(1)
runs = r.json().get("workflow_runs", [])
for w in runs[:3]:
    print(f"  #{w['run_number']}  {w['status']:<12} {w['conclusion'] or '-':<10} {w['head_sha'][:7]}  {w['created_at']}")
if runs:
    latest = runs[0]
    open("_run_id.txt","w").write(str(latest["id"]))
    print("\n最新 run id:", latest["id"], "状态:", latest["status"])
