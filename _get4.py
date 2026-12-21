import subprocess, time, io, zipfile, os, sys
import requests, urllib3
urllib3.disable_warnings()
tok = [l.split("=",1)[1].strip() for l in
       subprocess.run(["C:\\Program Files\\Git\\cmd\\git.exe","credential","fill"],
                      input=b"protocol=https\nhost=github.com\n\n",
                      capture_output=True, timeout=20).stdout.decode().splitlines()
       if l.startswith("password=")][0]
H = {"Authorization":"Bearer "+tok, "Accept":"application/vnd.github+json"}
R = "https://api.github.com/repos/vorsidao-afk/IOS"

print("=== 最近 5 次运行 ===")
for w in requests.get(R+"/actions/runs?per_page=5", headers=H, timeout=20).json()["workflow_runs"]:
    print(f"  #{w['run_number']} {w['status']:<12} {str(w['conclusion']):<10} {w['head_sha'][:7]} {w['event']}")

print("\n=== 手动触发 ===")
r = requests.post(f"{R}/actions/workflows/build-ios.yml/dispatches",
                  headers=H, json={"ref":"main"}, timeout=20)
print("  dispatch:", r.status_code)

time.sleep(8)
for i in range(40):
    w = requests.get(R+"/actions/runs?per_page=1", headers=H, timeout=20).json()["workflow_runs"][0]
    print(f"[{i*15:3d}s] #{w['run_number']} {w['status']} {w['conclusion'] or ''}")
    if w["status"] == "completed": break
    time.sleep(15)

if w["conclusion"] != "success":
    print("\n结果:", w["conclusion"])
    jobs = requests.get(f"{R}/actions/runs/{w['id']}/jobs", headers=H, timeout=20).json()["jobs"]
    for j in jobs:
        print(" job:", j["name"], j["conclusion"])
        for s in j.get("steps", []):
            print(f"   - {s['name']}: {s['conclusion']}")
    sys.exit(1)

arts = requests.get(f"{R}/actions/runs/{w['id']}/artifacts", headers=H, timeout=20).json()["artifacts"]
z = requests.get(arts[0]["archive_download_url"], headers={"Authorization":"Bearer "+tok}, timeout=120)
os.makedirs("build3", exist_ok=True)
zipfile.ZipFile(io.BytesIO(z.content)).extractall("build3")
print("\n解出:", os.listdir("build3"))
cli = "build3/ReplicaProbeCLI"
if os.path.exists(cli): print("CLI:", os.path.getsize(cli), "B")
else: print("❗没有 CLI")
