import paramiko, time
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=20, allow_agent=False, look_for_keys=False)
def sudo(inner,t=180):
    si,so,se=c.exec_command("echo 1111 | sudo -S -p '' sh -c "+repr(inner)+" 2>&1", timeout=t)
    return so.read().decode("utf-8","replace")

plist = '''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>Label</key><string>re.frida.server</string>
<key>ProgramArguments</key>
<array><string>/var/jb/usr/sbin/frida-server</string><string>-l</string><string>0.0.0.0</string></array>
<key>RunAtLoad</key><true/>
<key>KeepAlive</key><true/>
<key>StandardOutPath</key><string>/var/mobile/frida.log</string>
<key>StandardErrorPath</key><string>/var/mobile/frida.log</string>
<key>UserName</key><string>root</string>
</dict></plist>'''
b64 = __import__("base64").b64encode(plist.encode()).decode()
out = sudo("mkdir -p /var/jb/Library/LaunchDaemons && "
           f"echo '{b64}' | base64 -d > /var/jb/Library/LaunchDaemons/re.frida.server.plist && "
           "chmod 644 /var/jb/Library/LaunchDaemons/re.frida.server.plist && "
           "launchctl unload /var/jb/Library/LaunchDaemons/re.frida.server.plist 2>/dev/null; "
           "launchctl load -w /var/jb/Library/LaunchDaemons/re.frida.server.plist 2>&1; sleep 3; "
           "echo '--- ps ---'; ps aux | grep frida | grep -v grep | head -3; "
           "echo '--- log ---'; head -8 /var/mobile/frida.log 2>/dev/null")
print(out.strip()[:1500])
c.close()
