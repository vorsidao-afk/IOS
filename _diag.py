import paramiko
HOST, USER, PWD = "192.168.2.169", "mobile", "1111"
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, 22, USER, PWD, timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd, t=90):
    si, so, se = c.exec_command(cmd, timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")

checks = [
 ("日志文件是否存在", "ls -l /var/mobile/Media/ReplicaProbe.log /tmp/ReplicaProbe.log 2>&1"),
 ("日志内容", "cat /var/mobile/Media/ReplicaProbe.log 2>/dev/null | tail -40; echo '---'; cat /tmp/ReplicaProbe.log 2>/dev/null | tail -20"),
 ("11:20 后的崩溃日志", "find /var/mobile/Library/Logs/CrashReporter -newermt '2026-12-21 11:20' -type f 2>/dev/null | head -10"),
 ("二进制基本信息", "file /var/jb/Applications/ReplicaProbe.app/ReplicaProbe 2>&1; ls -l /var/jb/Applications/ReplicaProbe.app/ReplicaProbe"),
]
for name, cmd in checks:
    rc, out, err = run(cmd)
    print(f"\n===== {name} (rc={rc}) =====")
    print((out.strip() or "(空)")[:1500])
    if err.strip(): print("[stderr]", err.strip()[:300])
c.close()
