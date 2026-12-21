import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def sudo(inner,t=300):
    si,so,se=c.exec_command("echo 1111 | sudo -S -p '' sh -c "+repr(inner)+" 2>&1", timeout=t)
    return so.read().decode("utf-8","replace")
print("=== 完整输出（末 25 行）===")
out = sudo("rm -f /var/mobile/Media/ReplicaProbe.log; /var/jb/usr/bin/ReplicaProbeCLI http://192.168.2.15:8787 > /tmp/cli.out 2>&1; echo \"RC=$?\"; tail -25 /tmp/cli.out", t=300)
print(out.strip()[-2500:])
print("\n=== 日志文件尾部 ===")
out2 = sudo("tail -12 /var/mobile/Media/ReplicaProbe.log 2>/dev/null; echo '---'; ls -l /var/mobile/Media/ReplicaProbe.log 2>&1")
print(out2.strip()[:1500])
c.close()
