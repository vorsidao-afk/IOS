import paramiko, time, os
HOST, USER, PWD = "192.168.2.169", "mobile", "1111"
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, 22, USER, PWD, timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd, t=120):
    si, so, se = c.exec_command(cmd, timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")
def sudorun(inner, t=120):
    return run("echo 1111 | sudo -S -p '' sh -c " + repr(inner) + " 2>&1", t)

# 1) 上传新 .app
sftp = c.open_sftp()
stage = "/var/mobile/RP_new.app"
try:
    for r, d, fs in sftp.walk(stage):
        for f in fs: sftp.remove(os.path.join(r, f))
        for dd in d: sftp.rmdir(os.path.join(r, dd))
    sftp.rmdir(stage)
except Exception: pass
sftp.mkdir(stage)
for f in os.listdir("build2/ReplicaProbe.app"):
    sftp.put(os.path.join("build2/ReplicaProbe.app", f), stage + "/" + f)
print("上传完成:", os.listdir("build2/ReplicaProbe.app"))
sftp.close()

# 2) 杀旧进程 + 干净重装 + uicache
print("\n=== 重装 ===")
inner = (f"pkill -f ReplicaProbe; "
         f"rm -rf /var/jb/Applications/ReplicaProbe.app; "
         f"cp -R {stage} /var/jb/Applications/ReplicaProbe.app; "
         f"chown -R root:wheel /var/jb/Applications/ReplicaProbe.app; "
         f"chmod -R 755 /var/jb/Applications/ReplicaProbe.app; "
         f"uicache -a; ls -l /var/jb/Applications/ReplicaProbe.app/")
rc, out, err = sudorun(inner)
print(out.strip()[:800])

# 3) 放 autorun 标记 + 清空日志
run("touch /var/mobile/Media/autorun; rm -f /var/mobile/Media/ReplicaProbe.log; echo ok")

# 4) 以 root 后台启动（root 才能读 keychain-2.db）
print("\n=== 启动 App（root）===")
rc, out, err = sudorun("cd /var/jb/Applications/ReplicaProbe.app && (./ReplicaProbe > /tmp/rp3.txt 2>&1 &); sleep 3; ps aux | grep ReplicaProbe | grep -v grep | head -3")
print(out.strip()[:600])
c.close()
print("\n已启动，等 45 秒后读日志…")
