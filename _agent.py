import paramiko, os
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=20, allow_agent=False, look_for_keys=False)
def sudo(inner,t=600):
    si,so,se=c.exec_command("echo 1111 | sudo -S -p '' sh -c "+repr(inner)+" 2>&1", timeout=t)
    return so.read().decode("utf-8","replace")
src = "../frida_deb/./var/jb/usr/lib/frida-1.0/frida-agent.dylib"
if not os.path.exists(src):
    src = "../frida_deb/var/jb/usr/lib/frida-1.0/frida-agent.dylib"
print("上传 agent:", os.path.getsize(src), "B")
sftp = c.open_sftp()
sftp.put(src, "/var/mobile/frida-agent.dylib")
sftp.close()
out = sudo("mkdir -p /var/jb/usr/lib/frida-1.0 && "
           "rm -f /var/jb/usr/lib/frida-1.0/frida-agent.dylib /var/jb/usr/lib/frida-agent.dylib && "
           "cp /var/mobile/frida-agent.dylib /var/jb/usr/lib/frida-1.0/frida-agent.dylib && "
           "cp /var/mobile/frida-agent.dylib /var/jb/usr/lib/frida-agent.dylib && "
           "chmod 755 /var/jb/usr/lib/frida-agent.dylib /var/jb/usr/lib/frida-1.0/frida-agent.dylib && "
           "ls -l /var/jb/usr/lib/frida-agent.dylib /var/jb/usr/lib/frida-1.0/frida-agent.dylib && "
           "launchctl unload /var/jb/Library/LaunchDaemons/re.frida.server.plist 2>/dev/null; sleep 1; "
           "launchctl load -w /var/jb/Library/LaunchDaemons/re.frida.server.plist; sleep 3; "
           "ps aux | grep frida-server | grep -v grep | head -2")
print(out.strip()[:1200])
c.close()
