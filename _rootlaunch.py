import paramiko, time
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def sudorun(inner, t=90):
    si, so, se = c.exec_command("echo 1111 | sudo -S -p '' sh -c " + repr(inner) + " 2>&1", timeout=t)
    return si, so.read().decode("utf-8","replace")

print("=== root 后台启动 App，5 秒后看是否存活 ===")
cmd = ("cd /var/jb/Applications/ReplicaProbe.app && "
       "(./ReplicaProbe > /tmp/rp_root.txt 2>&1 &) ; sleep 5 ; "
       "ps aux | grep -i 'ReplicaProbe' | grep -v grep ; echo '--- ps done ---' ; "
       "echo '--- 输出 ---' ; cat /tmp/rp_root.txt 2>/dev/null | head -20")
si, out = sudorun(cmd, t=60)
print(out.strip()[:1500])

print("\n=== 检查是否生成了日志文件 ===")
si, out = sudorun("ls -l /var/mobile/Media/ReplicaProbe.log /tmp/ReplicaProbe.log 2>&1")
print(out.strip()[:400])
c.close()
