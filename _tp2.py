import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd,t=180):
    si,so,se=c.exec_command(cmd,timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")

for name, cmd in [
 ("plutil 是否可用", "which plutil; plutil -h 2>&1 | head -2"),
 ("TP 的偏好 plist 在哪个容器", "find /var/mobile/Containers/Data/Application -maxdepth 3 -name 'com.global.wallet.ios.plist' 2>/dev/null"),
 ("全局搜 tokenpocket 关键词（容器名/路径）", "find /var/mobile/Containers/Data/Application -maxdepth 2 -iname '*tokenpocket*' -o -maxdepth 2 -iname '*tp*' 2>/dev/null | head -10"),
 ("容器总数", "ls /var/mobile/Containers/Data/Application | wc -l"),
]:
    rc,out,err = run(cmd)
    print(f"\n===== {name} (rc={rc}) =====")
    print((out.strip() or "(空)")[:900])
    if err.strip(): print("[stderr]", err.strip()[:200])
c.close()
