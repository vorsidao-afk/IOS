import paramiko, time
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def run(cmd, t=120):
    si, so, se = c.exec_command(cmd, timeout=t)
    return so.channel.recv_exit_status(), so.read().decode("utf-8","replace"), se.read().decode("utf-8","replace")
def sudo(inner, t=120):
    return run("echo 1111 | sudo -S -p '' sh -c " + repr(inner) + " 2>&1", t)

print("=== 杀掉所有 ReplicaProbe ===")
rc, out, err = sudo("for p in $(ps -eo pid,comm | grep -i replica | awk '{print $1}'); do kill -9 $p 2>/dev/null; done; sleep 2; ps aux | grep -i replica | grep -v grep | head -5; echo '--- 清空 ---'")
print(out.strip()[:600])

print("\n=== 重新放 autorun 标记 + 清日志 ===")
run("touch /var/mobile/Media/autorun; rm -f /var/mobile/Media/ReplicaProbe.log")

print("\n=== 启动唯一实例（root，前台重定向到文件）===")
rc, out, err = sudo("cd /var/jb/Applications/ReplicaProbe.app && (./ReplicaProbe > /tmp/rp4.txt 2>&1 &) ; sleep 4 ; "
                    "ps aux | grep ReplicaProbe | grep -v grep | head -3 ; echo '--- 输出 ---' ; cat /tmp/rp4.txt | head -20")
print(out.strip()[:1500])
c.close()
