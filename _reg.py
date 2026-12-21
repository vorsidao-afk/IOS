import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd, t=90):
    si, so, se = c.exec_command(cmd, timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")

def sudorun(inner, t=90):
    return run("echo 1111 | sudo -S -p '' sh -c " + repr(inner) + " 2>&1", t)

for name, cmd in [
  ("Applications 目录", "ls -la /var/jb/Applications/ 2>&1"),
  ("ReplicaProbe 包内容", "ls -la /var/jb/Applications/ReplicaProbe.app/ 2>&1"),
  ("Info.plist 可读性", "head -3 /var/jb/Applications/ReplicaProbe.app/Info.plist 2>&1"),
  ("uicache 列表里的 replica", "echo 1111 | sudo -S -p '' uicache -l 2>&1 | grep -i replica; echo '(end)'"),
  ("已注册应用总数", "echo 1111 | sudo -S -p '' uicache -l 2>&1 | wc -l"),
]:
    rc, out, err = run(cmd)
    print(f"\n===== {name} (rc={rc}) =====")
    print((out.strip() or "(空)")[:1200])
    if err.strip(): print("[stderr]", err.strip()[:300])
c.close()
