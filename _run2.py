import paramiko, time, os
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd,t=300):
    si,so,se=c.exec_command(cmd,timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")
def sudo(inner,t=300):
    return run("echo 1111 | sudo -S -p '' sh -c "+repr(inner)+" 2>&1", t)

sftp=c.open_sftp(); sftp.put("build4/ReplicaProbeCLI","/tmp/ReplicaProbeCLI"); sftp.close()
rc,out,err = sudo("cp /tmp/ReplicaProbeCLI /var/jb/usr/bin/ReplicaProbeCLI && chmod 755 /var/jb/usr/bin/ReplicaProbeCLI && "
                  "rm -f /var/mobile/Media/ReplicaProbe.log && echo ok")
print("安装:", out.strip()[:100])

print("\n=== 运行 ===")
rc,out,err = sudo("/var/jb/usr/bin/ReplicaProbeCLI http://192.168.2.15:8787 2>&1 | grep -E '扫描容器数|阶段|命中 |zip:|上传|汇总|已装' | tail -25", t=240)
print(out.strip()[:2500])
c.close()
