import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
si, so, se = c.exec_command("cat /var/mobile/Media/ReplicaProbe.log", timeout=30)
log = so.read().decode("utf-8","replace")
open("device_log.txt","w",encoding="utf-8").write(log)
print("=== 设备日志（共 %d 字节）===" % len(log))
print(log)
c.close()
