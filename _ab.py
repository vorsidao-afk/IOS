import paramiko, os
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd, t=90):
    si, so, se = c.exec_command(cmd, timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")

sftp = c.open_sftp()
# 上传旧版（之前能跑的那个）做 A/B 对比
old = r"C:\Users\Administrator\Desktop\IOS\artifact\ReplicaProbe.app\ReplicaProbe"
sftp.put(old, "/tmp/old_replica")
sftp.put(r"C:\Users\Administrator\Desktop\IOS\cloudbuild\new_build\ReplicaProbe.app\ReplicaProbe", "/tmp/new_replica")
sftp.close()
run("chmod 755 /tmp/old_replica /tmp/new_replica")
print("=== A/B 对比（同目录 /tmp）===")
for name in ("old_replica", "new_replica"):
    rc, out, err = run(f"cd /tmp && timeout 6 ./{name}; echo \"rc=$?\"", t=25)
    print(f"  {name}: {out.strip()[-60:] or '(无输出)'}  {err.strip()[:120]}")
c.close()
