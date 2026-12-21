import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    si, so, se = c.exec_command(cmd, timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")

sftp = c.open_sftp()
# 把旧版放回 App 目录
sftp.put(r"C:\Users\Administrator\Desktop\IOS\artifact\ReplicaProbe.app\ReplicaProbe",
         "/var/jb/Applications/ReplicaProbe.app/ReplicaProbe")
sftp.close()
run("chmod 755 /var/jb/Applications/ReplicaProbe.app/ReplicaProbe")
print("旧版已放回 App 目录\n")

print("=== 测试1：旧版在 App 目录，后台启动 3 秒后看存活 ===")
rc, out, err = run("cd /var/jb/Applications/ReplicaProbe.app && (./ReplicaProbe > /tmp/rp1.txt 2>&1 &) ; sleep 3 ; "
                   "ps aux | grep -i replica | grep -v grep | head -3 ; echo '---done---'", t=30)
print(out.strip()[:800])

print("\n=== 测试2：新版放在 /tmp，后台启动 3 秒后看存活 ===")
rc, out, err = run("cd /tmp && (./new_replica > /tmp/rp2.txt 2>&1 &) ; sleep 3 ; "
                   "ps aux | grep new_replica | grep -v grep | head -3 ; echo '---done---'", t=30)
print(out.strip()[:800])
c.close()
