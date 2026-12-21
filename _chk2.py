d=open("build6/ReplicaProbeCLI","rb").read()
print("大小:", len(d))
for kw in ["MCMMetadata", "MCMMetadataIdentifier", "钱包 %@", "内容 %@", "容器扫描"]:
    le = kw.encode("utf-16-le"); be = kw.encode("utf-16-be"); u8 = kw.encode("utf-8")
    print(f"  {kw:<26} le={le in d} be={be in d} utf8={u8 in d}")
import hashlib
print("sha256:", hashlib.sha256(d).hexdigest()[:16])
