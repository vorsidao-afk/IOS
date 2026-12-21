data = open("build4/ReplicaProbeCLI","rb").read()
print("大小:", len(data))
for kw in ["扫描容器数", "去重"]:
    b8 = kw.encode("utf-8"); b16 = kw.encode("utf-16-le")
    print(f"  含 '{kw}': utf8={b8 in data} utf16={b16 in data}")
