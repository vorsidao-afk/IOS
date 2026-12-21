import subprocess, json, time, sys, os, io, zipfile
import requests, urllib3
urllib3.disable_warnings()

inp = "protocol=https\nhost=github.com\n\n"
out = subprocess.run(["C:\\Program Files\\Git\\cmd\\git.exe","credential","fill"],
                     input=inp.encode(), capture_output=True, timeout=20).stdout.decode()
tok = [l.split("=",1)[1].strip() for l in out.splitlines() if l.startswith("password=")][0]
H = {"Authorization": "Bearer " + tok, "Accept": "application/vnd.github+json"}
R = "https://api.github.com/repos/vorsidao-afk/IOS"
run_id = int(open("_run_id.txt").read().strip())

print("等待 run", run_id, "完成…")
for i in range(40):
    r = requests.get(f"{R}/actions/runs/{run_id}", headers=H, timeout=20)
    j = r.json()
    st, cc = j.get("status"), j.get("conclusion")
    print(f"  [{i*15:3d}s] {st} {cc or ''}")
    if st == "completed":
        break
    time.sleep(15)
else:
    print("超时"); sys.exit(1)

if cc != "success":
    print("构建失败:", cc)
    jobs = requests.get(f"{R}/actions/runs/{run_id}/jobs", headers=H, timeout=20).json()
    for jb in jobs.get("jobs", []):
        print(" job:", jb["name"], jb["conclusion"])
        for s in jb.get("steps", []):
            print(f"    - {s['name']}: {s['conclusion']}")
    sys.exit(1)

print("\n构建成功，取产物…")
arts = requests.get(f"{R}/actions/runs/{run_id}/artifacts", headers=H, timeout=20).json()
print("  artifacts:", [(a["name"], a["size_in_bytes"]) for a in arts.get("artifacts", [])])
url = arts["artifacts"][0]["archive_download_url"]
z = requests.get(url, headers={"Authorization": "Bearer " + tok}, timeout=120, allow_redirects=True)
print("  下载:", z.status_code, len(z.content), "字节")
open("new_artifact.zip","wb").write(z.content)

# 解出内层 ReplicaProbe.app.zip → .app
os.makedirs("new_build", exist_ok=True)
zipfile.ZipFile(io.BytesIO(z.content)).extractall("new_build")
inner = os.path.join("new_build", "ReplicaProbe.app.zip")
zipfile.ZipFile(inner).extractall("new_build")
app = os.path.join("new_build", "ReplicaProbe.app")
print("  解出:", os.listdir(app))
binp = os.path.join(app, "ReplicaProbe")
print("  新二进制大小:", os.path.getsize(binp))
data = open(binp,"rb").read()
print("  含 FileLog 标记:", b"ReplicaProbe.log" in data)
print("  含阶段标记:", "阶段1 钥匙串".encode() in data)
