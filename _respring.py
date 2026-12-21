import paramiko, time
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def sudorun(inner, t=120):
    si, so, se = c.exec_command("echo 1111 | sudo -S -p '' sh -c " + repr(inner) + " 2>&1", timeout=t)
    return so.read().decode("utf-8","replace")

print("=== uicache -a ===")
print(sudorun("uicache -a")[:500])
print("=== killall SpringBoard（桌面刷新，不会丢越狱）===")
print(sudorun("killall SpringBoard 2>&1; echo done")[:300])
time.sleep(6)
print("=== 刷新后 uicache 列表确认 ===")
print(sudorun("uicache -l 2>&1 | grep -i replica")[:300])
c.close()
