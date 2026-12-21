import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def sudo(inner,t=300):
    si,so,se=c.exec_command("echo 1111 | sudo -S -p '' sh -c "+repr(inner)+" 2>&1", timeout=t)
    return so.read().decode("utf-8","replace")
out = sudo("/var/jb/usr/bin/ReplicaProbeCLI http://192.168.2.15:8787 2>&1 | grep -E 'zip:|上传|汇总|已装 App' | tail -8", t=240)
print(out.strip()[:1200])
c.close()
