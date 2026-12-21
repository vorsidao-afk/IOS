import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    si, so, se = c.exec_command(cmd, timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")

rc, out, err = run("ls -l /var/mobile/Media/ReplicaProbe.log 2>&1; echo '======'; cat /var/mobile/Media/ReplicaProbe.log 2>/dev/null")
print(out.strip()[:4000])
print("\n=== 进程 ===")
rc, out, err = run("ps aux | grep ReplicaProbe | grep -v grep | head -5")
print(out.strip())
c.close()
