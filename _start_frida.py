import paramiko, time
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=20, allow_agent=False, look_for_keys=False)
def sudo(inner,t=180):
    si,so,se=c.exec_command("echo 1111 | sudo -S -p '' sh -c "+repr(inner)+" 2>&1", timeout=t)
    return so.read().decode("utf-8","replace")
print("=== 启动 frida-server（后台，监听 0.0.0.0:27042）===")
out = sudo("(setsid /var/jb/usr/sbin/frida-server -l 0.0.0.0 > /var/mobile/frida.log 2>&1 &) ; sleep 3 ; "
           "ps aux | grep frida-server | grep -v grep | head -3 ; echo '--- 端口 ---' ; "
           "(netstat -an 2>/dev/null || cat /proc/net/tcp 2>/dev/null) | grep -E '27042|692A' | head -3 ; "
           "echo '--- 日志 ---' ; head -5 /var/mobile/frida.log 2>/dev/null")
print(out.strip()[:1200])
c.close()
