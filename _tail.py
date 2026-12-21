import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
si, so, se = c.exec_command("tail -30 /var/mobile/Media/ReplicaProbe.log", timeout=30)
print("=== 设备日志尾部 ===")
print(so.read().decode("utf-8","replace"))
c.close()
