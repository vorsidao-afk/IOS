import subprocess, time, io, zipfile, os, sys
import requests, urllib3
urllib3.disable_warnings()
tok=[l.split("=",1)[1].strip() for l in subprocess.run(
    ["C:\\Program Files\\Git\\cmd\\git.exe","credential","fill"],
    input=b"protocol=https\nhost=github.com\n\n",capture_output=True,timeout=20
    ).stdout.decode().splitlines() if l.startswith("password=")][0]
H={"Authorization":"Bearer "+tok,"Accept":"application/vnd.github+json"}
R="https://api.github.com/repos/vorsidao-afk/IOS"
sha = subprocess.run(["C:\\Program Files\\Git\\cmd\\git.exe","rev-parse","--short","HEAD"],
                     capture_output=True).stdout.decode().strip()
print("本地 HEAD:", sha)
for i in range(45):
    runs = requests.get(R+"/actions/runs?per_page=5",headers=H,timeout=20).json()["workflow_runs"]
    w = next((r for r in runs if r["head_sha"].startswith(sha)), None)
    if w is None:
        print(f"[{i*15:3d}s] 还没出现该 commit 的运行")
    else:
        print(f"[{i*15:3d}s] #{w['run_number']} {w['status']} {w['conclusion'] or ''}")
        if w["status"]=="completed":
            if w["conclusion"]!="success": sys.exit(1)
            break
    time.sleep(15)
arts=requests.get(f"{R}/actions/runs/{w['id']}/artifacts",headers=H,timeout=20).json()["artifacts"]
z=requests.get(arts[0]["archive_download_url"],headers={"Authorization":"Bearer "+tok},timeout=120)
os.makedirs("build8",exist_ok=True)
zipfile.ZipFile(io.BytesIO(z.content)).extractall("build8")
print("CLI:", os.path.getsize("build8/ReplicaProbeCLI"),"B")
