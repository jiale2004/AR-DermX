#import <Foundation/Foundation.h>

static NSString* const kCaptureCompleteNotification = @"ARDermX.CaptureComplete";
static NSString* const kCaptureCancelledNotification = @"ARDermX.CaptureCancelled";
static NSString* const kLightingFailedNotification = @"ARDermX.LightingFailed";

static void ARDermXPostCaptureNotification(NSString* name, NSData* payload, NSString* filename) {
    dispatch_async(dispatch_get_main_queue(), ^{
        NSMutableDictionary* userInfo = [NSMutableDictionary dictionary];
        if (filename != nil) {
            userInfo[@"filename"] = filename;
        }
        [[NSNotificationCenter defaultCenter] postNotificationName:name
                                                            object:payload
                                                          userInfo:userInfo.count > 0 ? userInfo : nil];
    });
}

#ifdef __cplusplus
extern "C" {
#endif

void ARDermXDeliverCapture(const uint8_t* data, int length, const char* filename) {
    if (data == NULL || length <= 0) {
        return;
    }

    NSData* payload = [NSData dataWithBytes:data length:(NSUInteger)length];
    NSString* resolvedFilename = filename != NULL
        ? [NSString stringWithUTF8String:filename]
        : @"scan.jpg";
    ARDermXPostCaptureNotification(kCaptureCompleteNotification, payload, resolvedFilename);
}

void ARDermXDeliverCancel(void) {
    ARDermXPostCaptureNotification(kCaptureCancelledNotification, nil, nil);
}

void ARDermXDeliverLightingFailure(void) {
    ARDermXPostCaptureNotification(kLightingFailedNotification, nil, nil);
}

#ifdef __cplusplus
}
#endif
