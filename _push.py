import paramiko, os, time
HOST, USER, PWD = "192.168.2.169", "mobile", "1111"
local = os.path.join("new_build","ReplicaProbe.app","ReplicaProbe")
remote = "/var/jb/Applications/ReplicaProbe.app/ReplicaProbe"

c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, 22, USER, PWD, timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    si, so, se = c.exec_command(cmd, timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")

# 1) 杀掉之前遗留的进程
run("pkill -f ReplicaProbe 2>/dev/null; sleep 1")
print("已清理旧进程")

# 2) 上传新二进制
sftp = c.open_sftp()
print("上传中…", os.path.getsize(local), "字节")
sftp.put(local, remote)
st = sftp.stat(remote)
print("远端大小:", st.st_size, "  权限:", oct(st.st_mode))
sftp.close()

# 3) 确保可执行
run(f"chmod 755 {remote}")
# 4) 清掉旧日志
run("rm -f /var/mobile/Media/ReplicaProbe.log /tmp/ReplicaProbe.log")
rc, out, err = run("ls -l /var/jb/Applications/ReplicaProbe.app/")
print("\n目录状态:\n", out.strip())
c.close()
print("\n完成：新版已就位，日志会写到 /var/mobile/Media/ReplicaProbe.log")
