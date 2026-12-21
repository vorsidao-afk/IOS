import subprocess, time, json
import requests, urllib3
urllib3.disable_warnings()
tok = [l.split("=",1)[1].strip() for l in
       subprocess.run(["C:\\Program Files\\Git\\cmd\\git.exe","credential","fill"],
                      input=b"protocol=https\nhost=github.com\n\n",
                      capture_output=True, timeout=20).stdout.decode().splitlines()
       if l.startswith("password=")][0]
H = {"Authorization":"Bearer "+tok, "Accept":"application/vnd.github+json"}
R = "https://api.github.com/repos/vorsidao-afk/IOS"

w = requests.get(R+"/actions/runs?per_page=1", headers=H, timeout=20).json()["workflow_runs"][0]
print("run #", w["run_number"], w["status"], w["conclusion"])
print("  created:", w["created_at"], " updated:", w["updated_at"])
print("  run_attempt:", w.get("run_attempt"))
jobs = requests.get(f"{R}/actions/runs/{w['id']}/jobs", headers=H, timeout=20).json()["jobs"]
for j in jobs:
    print(f" job: {j['name']}  status={j['status']} conclusion={j['conclusion']}")
    print(f"   started={j.get('started_at')} completed={j.get('completed_at')}")
    print(f"   runner={j.get('runner_name')} labels={j.get('labels')}")
    for s in j.get("steps", []):
        print(f"   - [{s['number']}] {s['name']}: {s['status']}/{s['conclusion']}")
    # 取消原因可能在 check_run / annotation
print("\n=== 账号额度 ===")
r = requests.get("https://api.github.com/user", headers=H, timeout=20)
print("  plan:", r.json().get("plan", {}))
