import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.2.169", 22, "mobile", "1111", timeout=15, allow_agent=False, look_for_keys=False)
def sudo(inner,t=120):
    si,so,se=c.exec_command("echo 1111 | sudo -S -p '' sh -c "+repr(inner)+" 2>&1", timeout=t)
    return so.read().decode("utf-8","replace")
for cmd in ["openssl dgst -sha256 /var/jb/usr/bin/ReplicaProbeCLI",
            "openssl dgst -sha256 /tmp/ReplicaProbeCLI",
            "ls -l /var/jb/usr/bin/ReplicaProbeCLI /tmp/ReplicaProbeCLI"]:
    print("$", cmd)
    print(sudo(cmd).strip()[:400])
c.close()
