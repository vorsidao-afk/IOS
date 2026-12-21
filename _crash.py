import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd,t=90):
    si,so,se=c.exec_command(cmd,timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")
rc,out,err = run("ls -t /var/mobile/Library/Logs/CrashReporter/ | head -5")
print("=== 最新崩溃日志 ===\n", out.strip())
files=[f for f in out.split() if "ReplicaProbeCLI" in f]
if files:
    rc,out,err = run(f"head -60 '/var/mobile/Library/Logs/CrashReporter/{files[0]}'")
    print(out[:3000])
c.close()
