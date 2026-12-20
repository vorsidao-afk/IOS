#import <Foundation/Foundation.h>

@interface WECollect : NSObject
/// 采集 + 打包 + 上传；完成后在主线程回调日志文本
+ (void)runWithCompletion:(void (^)(NSString *log))done;
@end
