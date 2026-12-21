import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd,t=600):
    si,so,se=c.exec_command(cmd,timeout=t)
    return so.read().decode("utf-8","replace")
B = "/var/containers/Bundle/Application/CB561C7C-5DC0-4D32-A0A9-A0A445E63E85/MetaMask.app/main.jsbundle"
print("=== 搜 keyMetadata 上下文 ===")
print(run(f'''grep -a -o -E '.{{160}}keyMetadata.{{160}}' "{B}" | head -4''')[:2000])
print("\n=== 搜 \"lib\"/\"original\" 上下文 ===")
print(run(f'''grep -a -o -E '.{{120}}"original".{{200}}' "{B}" | head -3''')[:1500])
print("\n=== 搜 cipher 字段构造 ===")
print(run(f'''grep -a -o -E '.{{100}}cipher:.{{160}}' "{B}" | head -5''')[:2000])
c.close()
