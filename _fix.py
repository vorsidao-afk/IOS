import paramiko
HOST, USER, PWD = "192.168.2.169", "mobile", "1111"
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, 22, USER, PWD, timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd, t=90):
    si, so, se = c.exec_command(cmd, timeout=t)
    return si, so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")

# 确认 sudo -S 可用
si, rc, out, err = run("echo 1111 | sudo -S -p '' id 2>&1")
print("=== sudo 测试 ===\n", out.strip())

inner = ("rm -rf /var/jb/Applications/ReplicaProbe.app && "
         "cp -R /var/mobile/ReplicaProbe_new.app /var/jb/Applications/ReplicaProbe.app && "
         "chown -R root:wheel /var/jb/Applications/ReplicaProbe.app && "
         "chmod -R 755 /var/jb/Applications/ReplicaProbe.app && "
         "echo OK_INSTALL && ls -l /var/jb/Applications/ReplicaProbe.app/ && uicache -a && echo OK_UICACHE")
si, rc, out, err = run("echo 1111 | sudo -S -p '' sh -c " + repr(inner) + " 2>&1")
print("\n=== 重装 ===\nrc=", rc)
print(out.strip()[:1500])
if err.strip(): print("[stderr]", err.strip()[:400])
c.close()
