import paramiko, time, os
HOST, USER, PWD = "192.168.2.169", "mobile", "1111"
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, 22, USER, PWD, timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd, t=300):
    si, so, se = c.exec_command(cmd, timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")
def sudo(inner, t=300):
    return run("echo 1111 | sudo -S -p '' sh -c " + repr(inner) + " 2>&1", t)

# 1) 上传 CLI
sftp = c.open_sftp()
sftp.put("build3/ReplicaProbeCLI", "/tmp/ReplicaProbeCLI")
sftp.close()
print("上传 CLI:", os.path.getsize("build3/ReplicaProbeCLI"), "B")

# 2) 安装 + 杀旧进程 + 清日志
rc, out, err = sudo("for p in $(ps -eo pid,comm | grep -i replica | awk '{print $1}'); do kill -9 $p 2>/dev/null; done; "
                    "cp /tmp/ReplicaProbeCLI /var/jb/usr/bin/ReplicaProbeCLI; "
                    "chown root:wheel /var/jb/usr/bin/ReplicaProbeCLI; chmod 755 /var/jb/usr/bin/ReplicaProbeCLI; "
                    "rm -f /var/mobile/Media/ReplicaProbe.log; "
                    "ls -l /var/jb/usr/bin/ReplicaProbeCLI")
print(out.strip()[:400])

# 3) 以 root 运行 CLI
print("\n=== 运行 ReplicaProbeCLI（最长 180 秒）===")
rc, out, err = sudo("/var/jb/usr/bin/ReplicaProbeCLI http://192.168.2.15:8787 2>&1", t=240)
print("rc=", rc)
print(out.strip()[:5000])
if err.strip(): print("[stderr]", err.strip()[:800])
c.close()
