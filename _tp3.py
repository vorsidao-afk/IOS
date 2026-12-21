import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd,t=240):
    si,so,se=c.exec_command(cmd,timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")

# 用 grep 在二进制的容器元数据里找 bundle id
cmd = (r'''for d in /var/mobile/Containers/Data/Application/*; do '''
       r'''m="$d/.com.apple.mobile_container_manager.metadata.plist"; '''
       r'''[ -f "$m" ] || continue; '''
       r'''if grep -a -q -E 'global\.wallet|imtoken|im\.token|metamask|MetaMask|okex|OKEx|phantom|tronlink|trust|bitkeep|bitpie' "$m" 2>/dev/null; then '''
       r'''id=$(grep -a -o -E 'com\.[A-Za-z0-9.\-]+|ph\.telegra[A-Za-z.]*|io\.metamask[A-Za-z.]*' "$m" | sort -u | tr '\n' ' '); '''
       r'''echo "$(basename $d)  <=  $id"; fi; done''')
rc,out,err = run(cmd)
print("=== 钱包类 App 的数据容器 ===")
print(out.strip() or "(空 — 一个都没有)")
if err.strip(): print("[stderr]", err.strip()[:300])

print("\n=== 对照：Telegram/微信 能否被这个方法找到 ===")
rc,out,err = run(r'''for d in /var/mobile/Containers/Data/Application/*; do m="$d/.com.apple.mobile_container_manager.metadata.plist"; '''
                r'''[ -f "$m" ] || continue; if grep -a -q -E 'telegra|tencent\.xin' "$m" 2>/dev/null; then '''
                r'''echo "$(basename $d) <= $(grep -a -o -E 'ph\.telegra[A-Za-z.]*|com\.tencent\.xin' "$m" | sort -u | tr '\n' ' ')"; fi; done''')
print(out.strip() or "(空)")
c.close()
