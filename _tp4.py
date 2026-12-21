import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd,t=240):
    si,so,se=c.exec_command(cmd,timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")

targets = {
 "TokenPocket": "277C23B3-D334-4636-AAF7-F527BB306138",
 "MetaMask":    "2D176C6B-BA17-45D2-856E-3439B1EF62CE",
 "OKX":         "CA29DFFF-AE1C-49CD-8611-030C734ACA69",
 "Phantom":     "20EE30BD-016C-43C4-8EB2-E0959382D6CB",
}
for name, uuid in targets.items():
    base = f"/var/mobile/Containers/Data/Application/{uuid}"
    rc,out,err = run(f"find {base} -type f -size +2k 2>/dev/null | head -40 | "
                     f"sed 's|{base}/||' | while read f; do echo \"$(stat -f%z '{base}/'\\\"$f\\\" 2>/dev/null)  $f\"; done")
    print(f"\n===== {name} ({uuid[:8]}) 文件 =====")
    print(out.strip()[:1800] or "(空)")
c.close()
