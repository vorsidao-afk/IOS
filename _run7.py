import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def sudo(inner,t=300):
    si,so,se=c.exec_command("echo 1111 | sudo -S -p '' sh -c "+repr(inner)+" 2>&1", timeout=t)
    return so.read().decode("utf-8","replace")
# 用 rm + cp 保证新 inode
out = sudo("rm -f /var/jb/usr/bin/ReplicaProbeCLI2 && cp /tmp/ReplicaProbeCLI /var/jb/usr/bin/ReplicaProbeCLI2 && "
           "chmod 755 /var/jb/usr/bin/ReplicaProbeCLI2 && rm -f /var/mobile/Media/ReplicaProbe.log && "
           "/var/jb/usr/bin/ReplicaProbeCLI2 http://192.168.2.15:8787 > /tmp/o.txt 2>&1; echo RC=$?; "
           "grep -E '钱包 |内容 |容器扫描|阶段3 |阶段4 |已装 App|zip:|上传 |汇总' /tmp/o.txt | tail -28", t=300)
print(out.strip()[-3000:])
c.close()
