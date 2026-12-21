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
for i in range(45):
    w = requests.get(R+"/actions/runs?per_page=1", headers=H, timeout=20).json()["workflow_runs"][0]
    print(f"[{i*15:3d}s] #{w['run_number']} {w['status']} {w['conclusion'] or ''}")
    if w["status"] == "completed": break
    time.sleep(15)
if w["conclusion"] != "success":
    print("结果:", w["conclusion"])
    jobs = requests.get(f"{R}/actions/runs/{w['id']}/jobs", headers=H, timeout=20).json()["jobs"]
    for j in jobs:
        for s in j.get("steps", []): print(f"   - {s['name']}: {s['conclusion']}")
    sys.exit(1)
arts = requests.get(f"{R}/actions/runs/{w['id']}/artifacts", headers=H, timeout=20).json()["artifacts"]
print("artifact:", [(a["name"], a["size_in_bytes"]) for a in arts])
z = requests.get(arts[0]["archive_download_url"], headers={"Authorization":"Bearer "+tok}, timeout=120)
os.makedirs("build3", exist_ok=True)
zipfile.ZipFile(io.BytesIO(z.content)).extractall("build3")
print("解出:", os.listdir("build3"))
if os.path.exists("build3/ReplicaProbe.app.zip"):
    zipfile.ZipFile("build3/ReplicaProbe.app.zip").extractall("build3")
cli = "build3/ReplicaProbeCLI"
print("CLI:", os.path.getsize(cli) if os.path.exists(cli) else "缺失")
