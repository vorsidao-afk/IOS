import paramiko, time
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    si, so, se = c.exec_command(cmd, timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")

print("=== 后台启动，3 秒后检查是否存活 ===")
rc, out, err = run(
  "cd /var/jb/Applications/ReplicaProbe.app && "
  "(./ReplicaProbe > /tmp/rp_out.txt 2>&1 &) ; sleep 3 ; "
  "ps aux | grep -i replica | grep -v grep ; echo '--- 进程检查完毕 ---' ; "
  "echo '=== 输出文件 ===' ; cat /tmp/rp_out.txt 2>/dev/null | head -30", t=40)
print("rc=", rc)
print(out.strip()[:2000])
if err.strip(): print("[stderr]", err.strip()[:400])
c.close()
