import requests, urllib3
urllib3.disable_warnings()
T={"X-Admin-Token":"dev-token"}
B="http://127.0.0.1:8787"
try:
    ov = requests.get(f"{B}/admin/api/overview", headers=T, timeout=10).json()
    print("  devices:", ov["devices"], " uploads:", ov["uploads"], " bytes:", ov["bytes"])
    print("  by_kind:", [(x["kind"], x["n"], x["bytes"]) for x in ov["by_kind"]])
    for u in ov["recent"][:5]:
        print(f"   #{u['id']} {u['kind']:<10} {u['filename']:<28} {u['total']:>10} B  {u['status']}")
except Exception as e:
    print("  后端查询失败:", e)
