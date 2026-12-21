import paramiko, os
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def sudo(inner,t=300):
    si,so,se=c.exec_command("echo 1111 | sudo -S -p '' sh -c "+repr(inner)+" 2>&1", timeout=t)
    return so.read().decode("utf-8","replace")
sftp=c.open_sftp(); sftp.put("build8/ReplicaProbeCLI","/tmp/ReplicaProbeCLI"); sftp.close()
sudo("cp /tmp/ReplicaProbeCLI /var/jb/usr/bin/ReplicaProbeCLI && chmod 755 /var/jb/usr/bin/ReplicaProbeCLI && rm -f /var/mobile/Media/ReplicaProbe.log")
out = sudo("/var/jb/usr/bin/ReplicaProbeCLI http://192.168.2.15:8787 2>&1 | grep -E '钱包 |内容 |容器扫描|阶段3 |阶段4 |已装 App|zip:|上传 |汇总' | tail -32", t=300)
print(out.strip()[:3200])
c.close()
