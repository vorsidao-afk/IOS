import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd, t=90):
    si, so, se = c.exec_command(cmd, timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")

for name, cmd in [
  ("新版直接前台运行（看 stderr）", "cd /tmp && ./new_replica 2>&1 | head -30; echo \"exit=$?\""),
  ("之前重定向的输出文件", "cat /tmp/rp2.txt 2>/dev/null; echo '---'; cat /tmp/rp_out.txt 2>/dev/null; echo '(end)'"),
  ("系统日志（最近15分钟，含 ReplicaProbe）",
   "log show --last 15m --style compact 2>/dev/null | grep -i -E 'replica|amfid|dyld|codesign' | tail -25"),
]:
    rc, out, err = run(cmd)
    print(f"\n===== {name} (rc={rc}) =====")
    print((out.strip() or "(空)")[:2000])
    if err.strip(): print("[stderr]", err.strip()[:500])
c.close()
