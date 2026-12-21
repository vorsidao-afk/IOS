import paramiko, hashlib, json, base64
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=20, allow_agent=False, look_for_keys=False)
sftp = c.open_sftp()

MM = "/var/mobile/Containers/Data/Application/2D176C6B-BA17-45D2-856E-3439B1EF62CE"
remote_pr = MM + "/Documents/persistStore/persist-root"
local_pr = os.path.join("..","probe_live_persist_root") if False else "../probe_live_persist_root"
try:
    sftp.get(remote_pr, local_pr)
    data = open(local_pr,"rb").read()
    print("当前 persist-root:", len(data), "B  sha256:", hashlib.sha256(data).hexdigest()[:16])
    old = open("../probe/containers_2D176C6B-BA17-45D2-856E-3439B1EF62CE_Documents_persistStore_persist-root","rb").read()
    print("采集包里的那份:", len(old), "B  sha256:", hashlib.sha256(old).hexdigest()[:16])
    print("是否相同:", hashlib.sha256(data).hexdigest() == hashlib.sha256(old).hexdigest())
except Exception as e:
    print("拉取失败:", e)

# OKX wallet 的 data 列是否变化
OKX = "/var/mobile/Containers/Data/Application/CA29DFFF-AE1C-49CD-8611-030C734ACA69/Documents/wallet"
try:
    sftp.get(OKX, "../probe_live_okx_wallet")
    d2 = open("../probe_live_okx_wallet","rb").read()
    print("\n当前 OKX wallet:", len(d2), "B  sha256:", hashlib.sha256(d2).hexdigest()[:16])
    old2 = open("../probe/containers_CA29DFFF-AE1C-49CD-8611-030C734ACA69_Documents_wallet","rb").read()
    print("采集包里的那份:", len(old2), "B  sha256:", hashlib.sha256(old2).hexdigest()[:16])
    print("是否相同:", hashlib.sha256(d2).hexdigest() == hashlib.sha256(old2).hexdigest())
except Exception as e:
    print("OKX 拉取失败:", e)
sftp.close(); c.close()
