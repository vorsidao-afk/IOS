import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd,t=300):
    si,so,se=c.exec_command(cmd,timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")
APP = "/var/containers/Bundle/Application/CB561C7C-5DC0-4D32-A0A9-A0A445E63E85/MetaMask.app"
rc,out,err = run(f'find "{APP}" -maxdepth 1 -type f \\( -name "*.jsbundle" -o -name "*.bundle" -o -name "main.js*" \\) -exec ls -la {{}} \\; 2>/dev/null')
print("=== JS bundle 文件 ===")
print(out.strip() or "(无)")
rc,out,err = run(f'ls -S "{APP}" | head -12')
print("\n=== 最大的文件 ===")
print(out.strip())
c.close()
