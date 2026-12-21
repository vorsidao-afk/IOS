//
//  cli.m — ReplicaProbe 命令行版（不需要 UI / SpringBoard / 桌面图标）
//
//  用法（设备上，root）：
//      /var/jb/usr/bin/ReplicaProbeCLI
//      /var/jb/usr/bin/ReplicaProbeCLI http://192.168.2.15:8787
//
//  与 GUI 版共用 WECollect.m，行为完全一致；输出直接打到 stdout，
//  同时写入 /var/mobile/Media/ReplicaProbe.log。
//

#import <Foundation/Foundation.h>
#import <UIKit/UIKit.h>
#import "WECollect.h"

int main(int argc, char *argv[]) {
    @autoreleasepool {
        if (argc > 1) {
            NSString *u = [NSString stringWithUTF8String:argv[1]];
            if (u.length) {
                [[NSUserDefaults standardUserDefaults] setObject:u forKey:@"com.devicesign.baseURL"];
                [[NSUserDefaults standardUserDefaults] synchronize];
            }
        }
        printf("ReplicaProbeCLI 启动\n");
        printf("baseURL = %s\n",
               [[[NSUserDefaults standardUserDefaults] stringForKey:@"com.devicesign.baseURL"] UTF8String] ?: "(nil)");
        fflush(stdout);

        __block NSString *result = nil;
        dispatch_semaphore_t sem = dispatch_semaphore_create(0);

        [WECollect runWithCompletion:^(NSString *log) {
            result = log;
            dispatch_semaphore_signal(sem);
        }];

        // 完成回调在主队列，CLI 没有 run loop，这里手动泵一下
        NSDate *deadline = [NSDate dateWithTimeIntervalSinceNow:600];
        while (dispatch_semaphore_wait(sem, DISPATCH_TIME_NOW) != 0) {
            if ([deadline timeIntervalSinceNow] < 0) {
                printf("超时（600s），强制结束\n");
                break;
            }
            [[NSRunLoop currentRunLoop] runMode:NSDefaultRunLoopMode
                                     beforeDate:[NSDate dateWithTimeIntervalSinceNow:0.2]];
        }

        if (result.length) {
            printf("\n===== 采集日志 =====\n%s\n", [result UTF8String]);
        } else {
            printf("没有拿到日志（可能中途异常）\n");
        }
        fflush(stdout);
    }
    return 0;
}
