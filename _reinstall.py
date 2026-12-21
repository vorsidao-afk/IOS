import paramiko, time, os
HOST, USER, PWD = "192.168.2.169", "mobile", "1111"
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, 22, USER, PWD, timeout=15, allow_agent=False, look_for_keys=False)

# 1) 上传完整的新 .app 到 /var/mobile
sftp = c.open_sftp()
remote_dir = "/var/mobile/ReplicaProbe_new.app"
try: sftp.rmdir(remote_dir)
except: pass
sftp.mkdir(remote_dir)
for f in os.listdir("new_build/ReplicaProbe.app"):
    sftp.put(os.path.join("new_build/ReplicaProbe.app", f), remote_dir + "/" + f)
    print("  上传", f, os.path.getsize(os.path.join("new_build/ReplicaProbe.app", f)), "B")
sftp.close()

# 2) 开 root 会话
sh = c.invoke_shell(width=200, height=50)
def read(t=2.0):
    time.sleep(t); buf = ""
    while sh.recv_ready(): buf += sh.recv(65535).decode("utf-8","replace")
    return buf
read(1)
sh.send("sudo -s\n"); time.sleep(0.8)
out = read(1.5)
if "assword" in out:
    sh.send("1111\n"); time.sleep(1.0)
    out += read(1.5)
print("\n提权输出尾部:", out.strip()[-200:])

cmds = [
  "rm -rf /var/jb/Applications/ReplicaProbe.app",
  f"cp -R {remote_dir} /var/jb/Applications/ReplicaProbe.app",
  "chown -R root:wheel /var/jb/Applications/ReplicaProbe.app",
  "chmod -R 755 /var/jb/Applications/ReplicaProbe.app",
  "ls -l /var/jb/Applications/ReplicaProbe.app/",
  "uicache -a 2>&1 | tail -3",
  "echo ===INSTALLED===",
]
for cmd in cmds:
    sh.send(cmd + "\n"); time.sleep(1.2)
    print(f"\n$ {cmd}\n{read(1.0).strip()[:600]}")
sh.send("exit\n"); time.sleep(0.5)
c.close()
