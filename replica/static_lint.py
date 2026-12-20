#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""replica/app/WECollect.m 静态体检：找出会让 clang 报错的常见问题。
    python replica/static_lint.py
"""
import re
import sys

P = "replica/app/WECollect.m"
src = open(P, encoding="utf-8").read()
MISSING = []


def need(cond, msg, hard=True):
    if cond:
        print("  [ok]   " + msg)
    else:
        print("  [FAIL] " + msg)
        if hard:
            MISSING.append(msg)


print("== 1. 头文件 ==")
need("#include <stdarg.h>" in src, "va_list 需要 stdarg.h")
need(("#include <string.h>" in src) or not re.search(r"\b(strlen|memcpy|memset|strcmp)\(", src),
     "strlen/memcpy/memset 需要 string.h")
need(("#include <stdlib.h>" in src) or not re.search(r"\b(malloc|calloc|realloc|free)\(", src),
     "malloc/free 需要 stdlib.h")
need(("#import <dispatch/dispatch.h>" in src) or "dispatch_semaphore" not in src,
     "dispatch_semaphore 需要 dispatch/dispatch.h")
need("#import <CommonCrypto/CommonHMAC.h>" in src, "CCHmac 需要 CommonHMAC.h")
need("#import <CommonCrypto/CommonDigest.h>" in src, "CC_SHA256 需要 CommonDigest.h")
need("#import <Security/Security.h>" in src, "SecItem* 需要 Security.h")

print("== 2. 括号与结构 ==")
for a, b in (("{", "}"), ("[", "]")):
    need(src.count(a) == src.count(b), "括号 %s%s 配平（%d/%d）" % (a, b, src.count(a), src.count(b)))
need(src.count("@implementation") == src.count("@end"), "@implementation/@end 配对")

print("== 3. 常见 Arc/类型坑 ==")
_bt = src.rfind("__bridge_transfer")
_cf = src.rfind("CFRelease")
need(_bt == -1 or _cf == -1 or _cf < _bt,
     "CFRelease 只在 bridge_transfer 之前（错误分支），无 double free")
need("__block NSDictionary *out" in src, "异步块里的返回值用了 __block")
need(src.count("dispatch_semaphore_wait") >= src.count("dispatch_semaphore_create"),
     "每个 semaphore 都有 wait")
need("if (!payload) payload = [NSData data];" in src, "ZipAdd 对 nil 有兜底")
need("if (exe.length)" in src, "CFBundleExecutable 为空有兜底")
need("subpathsAtPath" in src and src.count("subpathsAtPath") <= 2, "容器扫描是单次枚举（避免 O(n^2)）")

print("== 4. 方法/函数顺序 ==")
i_log = src.find("static void Log(")
i_first_use = src.find("Log(log")
need(i_log != -1 and (i_first_use == -1 or i_log < i_first_use), "Log() 在使用前定义")

print("== 5. 归纳 ==")
print("  行数: %d" % (src.count("\n") + 1))
if MISSING:
    print("  有 %d 项需要修：%s" % (len(MISSING), "; ".join(MISSING)))
    sys.exit(1)
print("  静态检查全部通过（仍以 clang 实际编译为准）")
