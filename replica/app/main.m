#import <UIKit/UIKit.h>
#import "WECollect.h"

@interface VC : UIViewController <UITextFieldDelegate>
@property (nonatomic, strong) UITextField *urlField;
@property (nonatomic, strong) UITextView *tv;
@end

@implementation VC

- (void)viewDidLoad {
    [super viewDidLoad];
    self.view.backgroundColor = [UIColor blackColor];
    self.title = @"ReplicaProbe";

    CGFloat w = self.view.bounds.size.width - 32;

    UILabel *t = [[UILabel alloc] initWithFrame:CGRectMake(16, 96, w, 30)];
    t.text = @"清洁室复刻 · 采集与回传";
    t.textColor = [UIColor colorWithRed:0.18 green:0.83 blue:0.75 alpha:1];
    t.font = [UIFont boldSystemFontOfSize:17];
    [self.view addSubview:t];

    // ---- 服务器地址（关键：不填就走 127.0.0.1，手机上等于发不出去）----
    UILabel *l = [[UILabel alloc] initWithFrame:CGRectMake(16, 130, w, 18)];
    l.text = @"服务器地址（NSUserDefaults: com.devicesign.baseURL）";
    l.textColor = [UIColor lightGrayColor];
    l.font = [UIFont systemFontOfSize:11];
    [self.view addSubview:l];

    self.urlField = [[UITextField alloc] initWithFrame:CGRectMake(16, 150, w, 40)];
    self.urlField.backgroundColor = [UIColor colorWithWhite:1 alpha:0.08];
    self.urlField.textColor = [UIColor whiteColor];
    self.urlField.font = [UIFont fontWithName:@"Menlo" size:13];
    self.urlField.layer.cornerRadius = 8;
    self.urlField.autocapitalizationType = UITextAutocapitalizationTypeNone;
    self.urlField.autocorrectionType = UITextAutocorrectionTypeNo;
    self.urlField.keyboardType = UIKeyboardTypeURL;
    self.urlField.returnKeyType = UIReturnKeyDone;
    self.urlField.delegate = self;
    self.urlField.leftView = [[UIView alloc] initWithFrame:CGRectMake(0, 0, 10, 1)];
    self.urlField.leftViewMode = UITextFieldViewModeAlways;
    self.urlField.placeholder = @"http://192.168.2.15:8787";
    NSString *saved = [[NSUserDefaults standardUserDefaults] stringForKey:@"com.devicesign.baseURL"];
    self.urlField.text = saved.length ? saved : @"";
    [self.view addSubview:self.urlField];

    UIButton *save = [UIButton buttonWithType:UIButtonTypeSystem];
    save.frame = CGRectMake(16, 198, 96, 36);
    [save setTitle:@"保存地址" forState:UIControlStateNormal];
    save.backgroundColor = [UIColor colorWithWhite:1 alpha:0.12];
    [save setTitleColor:[UIColor whiteColor] forState:UIControlStateNormal];
    save.layer.cornerRadius = 8;
    save.titleLabel.font = [UIFont boldSystemFontOfSize:13];
    [save addTarget:self action:@selector(saveTapped) forControlEvents:UIControlEventTouchUpInside];
    [self.view addSubview:save];

    UIButton *b = [UIButton buttonWithType:UIButtonTypeSystem];
    b.frame = CGRectMake(120, 198, w - 104, 36);
    [b setTitle:@"采集并上传" forState:UIControlStateNormal];
    b.backgroundColor = [UIColor colorWithRed:0.13 green:0.77 blue:0.37 alpha:1];
    [b setTitleColor:[UIColor whiteColor] forState:UIControlStateNormal];
    b.layer.cornerRadius = 8;
    b.titleLabel.font = [UIFont boldSystemFontOfSize:14];
    [b addTarget:self action:@selector(goTapped) forControlEvents:UIControlEventTouchUpInside];
    [self.view addSubview:b];

    CGFloat tvTop = 246;
    self.tv = [[UITextView alloc] initWithFrame:CGRectMake(16, tvTop, w, self.view.bounds.size.height - tvTop - 24)];
    self.tv.backgroundColor = [UIColor colorWithWhite:0.08 alpha:1];
    self.tv.textColor = [UIColor colorWithWhite:0.9 alpha:1];
    self.tv.font = [UIFont fontWithName:@"Menlo" size:10.5];
    self.tv.editable = NO;
    self.tv.text = @"点上面「采集并上传」开始。\n\n提示：只有越狱设备才能读到其他 App 的容器和 keychain-2.db。";
    [self.view addSubview:self.tv];
}

- (void)saveTapped {
    NSString *v = [self.urlField.text stringByTrimmingCharactersInSet:
                   [NSCharacterSet whitespaceAndNewlineCharacterSet]];
    if (v.length == 0) {
        v = @"127.0.0.1:8787";
    }
    if (![v hasPrefix:@"http://"] && ![v hasPrefix:@"https://"]) {
        v = [@"http://" stringByAppendingString:v];
    }
    [[NSUserDefaults standardUserDefaults] setObject:v forKey:@"com.devicesign.baseURL"];
    [[NSUserDefaults standardUserDefaults] synchronize];
    self.tv.text = [NSString stringWithFormat:@"已保存: %@\n\n现在可以点「采集并上传」。", v];
    [self.urlField resignFirstResponder];
}

- (BOOL)textFieldShouldReturn:(UITextField *)textField {
    [textField resignFirstResponder];
    return YES;
}

- (void)goTapped {
    NSString *u = [[NSUserDefaults standardUserDefaults] stringForKey:@"com.devicesign.baseURL"];
    if (!u.length) {
        self.tv.text = @"请先填写服务器地址再点保存。\n例如：http://192.168.2.15:8787";
        return;
    }
    self.tv.text = @"运行中…";
    [WECollect runWithCompletion:^(NSString *log) { self.tv.text = log; }];
}
@end

@interface AppDelegate : UIResponder <UIApplicationDelegate>
@property (nonatomic, strong) UIWindow *window;
@end

@implementation AppDelegate
- (BOOL)application:(UIApplication *)app didFinishLaunchingWithOptions:(NSDictionary *)o {
    self.window = [[UIWindow alloc] initWithFrame:UIScreen.mainScreen.bounds];
    UINavigationController *nav = [[UINavigationController alloc] initWithRootViewController:[VC new]];
    self.window.rootViewController = nav;
    [self.window makeKeyAndVisible];

    // 调试用：存在标记文件时自动跑一次采集（免去手动点击）
    if ([[NSFileManager defaultManager] fileExistsAtPath:@"/var/mobile/Media/autorun"]) {
        dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(2 * NSEC_PER_SEC)),
                       dispatch_get_main_queue(), ^{
            [WECollect runWithCompletion:^(NSString *log) { NSLog(@"[autorun]\n%@", log); }];
        });
    }
    return YES;
}
@end

int main(int argc, char *argv[]) {
    @autoreleasepool { return UIApplicationMain(argc, argv, nil, @"AppDelegate"); }
}
