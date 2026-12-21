import subprocess, requests, urllib3
urllib3.disable_warnings()
tok=[l.split("=",1)[1].strip() for l in subprocess.run(
    ["C:\\Program Files\\Git\\cmd\\git.exe","credential","fill"],
    input=b"protocol=https\nhost=github.com\n\n",capture_output=True,timeout=20
    ).stdout.decode().splitlines() if l.startswith("password=")][0]
H={"Authorization":"Bearer "+tok,"Accept":"application/vnd.github+json"}
R="https://api.github.com/repos/vorsidao-afk/IOS"
w=requests.get(R+"/actions/runs?per_page=1",headers=H,timeout=20).json()["workflow_runs"][0]
jobs=requests.get(f"{R}/actions/runs/{w['id']}/jobs",headers=H,timeout=20).json()["jobs"]
for j in jobs:
    for s in j.get("steps",[]):
        print(f"{s['number']} {s['name']}: {s['conclusion']}")
    print("job:", j["conclusion"])
logs=requests.get(f"{R}/actions/runs/{w['id']}/logs",headers=H,timeout=120)
import io,zipfile
z=zipfile.ZipFile(io.BytesIO(logs.content))
for n in z.namelist():
    if "编译" in n or "环境诊断" in n:
        txt=z.read(n).decode("utf-8","replace")
        lines=[l for l in txt.splitlines() if "error:" in l or "warning:" in l]
        print(f"\n=== {n} ===")
        for l in lines[:25]: print(" ", l[:200])
