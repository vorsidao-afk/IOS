import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def sudo(inner,t=180):
    si,so,se=c.exec_command("echo 1111 | sudo -S -p '' sh -c "+repr(inner)+" 2>&1", timeout=t)
    return so.read().decode("utf-8","replace")

print("=== 测试1：/tmp 里的副本直接跑（不同 inode）===")
print(sudo("chmod 755 /tmp/ReplicaProbeCLI; /tmp/ReplicaProbeCLI --version 2>&1 | head -3; echo RC=$?", t=30)[:400])

print("\n=== 测试2：拷成新文件名再跑 ===")
print(sudo("cp /tmp/ReplicaProbeCLI /var/jb/usr/bin/ReplicaProbeCLI_new && chmod 755 /var/jb/usr/bin/ReplicaProbeCLI_new && "
           "/var/jb/usr/bin/ReplicaProbeCLI_new 2>&1 | head -5; echo RC=$?", t=40)[:600])

print("\n=== 测试3：旧名字再跑一次确认 ===")
print(sudo("/var/jb/usr/bin/ReplicaProbeCLI 2>&1 | head -3; echo RC=$?", t=30)[:400])
c.close()
