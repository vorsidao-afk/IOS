import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd,t=900):
    si,so,se=c.exec_command(cmd,timeout=t)
    return so.read().decode("utf-8","replace")
B = "/var/containers/Bundle/Application/CB561C7C-5DC0-4D32-A0A9-A0A445E63E85/MetaMask.app/main.jsbundle"
tests = {
 "字面 cipher 出现次数": f'grep -a -o "cipher" "{B}" | wc -l',
 "字面 PBKDF2 出现次数": f'grep -a -o "PBKDF2" "{B}" | wc -l',
 "AES-GCM 出现次数": f'grep -a -o "AES-GCM" "{B}" | wc -l',
 "lib:original 模式": f'grep -a -o -E ".{{60}}lib[^a-zA-Z]{{1,3}}original.{{120}}" "{B}" | head -3',
 "cipher 属性赋值模式": f'grep -a -o -E ".{{80}}\\.cipher ?=.{{120}}" "{B}" | head -4',
 "encryptWithKey/deriveKey": f'grep -a -o -E ".{{60}}(deriveKey|deriveBits).{{140}}" "{B}" | head -4',
}
for k,cmd in tests.items():
    out = run(cmd)
    print(f"\n===== {k} =====")
    print(out.strip()[:1200] or "(空)")
c.close()
