import paramiko, json
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd,t=90):
    si,so,se=c.exec_command(cmd,timeout=t)
    return so.read().decode("utf-8","replace")
raw = run("cat /var/mobile/Library/Logs/CrashReporter/ReplicaProbeCLI-2026-12-21-124021.ips")
c.close()
# .ips 第一行 header，其余是 JSON
body = raw[raw.index("\n")+1:]
j = json.loads(body)
ft = j["faultingThread"]
th = j["threads"][ft]
print("崩溃线程:", ft, th.get("queue"), th.get("name"))
print("\n=== 栈顶 20 帧 ===")
for f in th["frames"][:20]:
    print(f"  {f.get('symbol','?'):<40} +{f.get('symbolLocation','')}  img={f.get('imageIndex')}")
imgs = j.get("usedImages", [])
print("\n=== 相关镜像 ===")
for i in {f.get('imageIndex') for f in th["frames"][:20]}:
    if i is not None and i < len(imgs):
        print(f"  [{i}] {imgs[i].get('name')}")
