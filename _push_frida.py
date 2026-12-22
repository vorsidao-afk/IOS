import paramiko, os, hashlib
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=20, allow_agent=False, look_for_keys=False)
def sudo(inner,t=180):
    si,so,se=c.exec_command("echo 1111 | sudo -S -p '' sh -c "+repr(inner)+" 2>&1", timeout=t)
    return so.read().decode("utf-8","replace")
sftp = c.open_sftp()
local = "../frida-server-ios"
print("上传 frida-server:", os.path.getsize(local), "B")
sftp.put(local, "/var/mobile/frida-server-new")
sftp.close()

# 关键：rm 再 cp，避免 inode 签名缓存问题
out = sudo("rm -f /var/jb/usr/sbin/frida-server && "
           "cp /var/mobile/frida-server-new /var/jb/usr/sbin/frida-server && "
           "chmod 755 /var/jb/usr/sbin/frida-server && chown root:wheel /var/jb/usr/sbin/frida-server && "
           "ls -l /var/jb/usr/sbin/frida-server && echo '--- 试运行版本 ---' && "
           "/var/jb/usr/sbin/frida-server --version 2>&1 | head -3")
print(out.strip()[:800])
c.close()
