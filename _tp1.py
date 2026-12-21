import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd,t=120):
    si,so,se=c.exec_command(cmd,timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")

# 用容器元数据把 bundle id 映射到 UUID
cmd = r'''
for d in /var/mobile/Containers/Data/Application/*; do
  m="$d/.com.apple.mobile_container_manager.metadata.plist"
  if [ -f "$m" ]; then
    id=$(plutil -extract MCMMetadataIdentifier raw -o - "$m" 2>/dev/null)
    case "$id" in
      *tokenpocket*|*global.wallet*|*metamask*|*imtoken*|*im.token*|*okx*|*okex*|*phantom*|*tronlink*|*trust*)
        echo "$id|$(basename $d)";;
    esac
  fi
done
'''
rc,out,err = run(cmd)
print("=== 钱包类 App 的容器 UUID ===")
print(out.strip() or "(空)")
if err.strip(): print("[stderr]", err.strip()[:300])
c.close()
