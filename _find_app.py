import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd,t=180):
    si,so,se=c.exec_command(cmd,timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")

# 找 MetaMask 的 Bundle 容器
rc,out,err = run(r'''for d in /var/containers/Bundle/Application/*; do
  m="$d/.com.apple.mobile_container_manager.metadata.plist"
  [ -f "$m" ] || continue
  if grep -a -q "io.metamask.MetaMask" "$m" 2>/dev/null; then echo "$d"; fi
done''')
print("MetaMask Bundle 容器:", out.strip() or "(未找到)")
base = out.strip().splitlines()[0] if out.strip() else ""
if base:
    rc,out,err = run(f'ls -la "{base}" | head -20; echo "---"; ls -la "{base}/MetaMask.app" 2>/dev/null | grep -iE "bundle|jsbundle|\\.js" | head -10')
    print(out[:1200])
c.close()
