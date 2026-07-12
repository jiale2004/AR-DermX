#import <AVFoundation/AVFoundation.h>
#import <Foundation/Foundation.h>

static NSString* const kCaptureCompleteNotification = @"ARDermX.CaptureComplete";
static NSString* const kCaptureCancelledNotification = @"ARDermX.CaptureCancelled";
static NSString* const kLightingFailedNotification = @"ARDermX.LightingFailed";
static NSString* const kGalleryRequestedNotification = @"ARDermX.GalleryRequested";
static NSString* const kLiveVerifyRequestedNotification = @"ARDermX.LiveVerifyRequested";
static NSString* const kLiveSessionSaveRequestedNotification = @"ARDermX.LiveSessionSaveRequested";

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

void ARDermXRequestGalleryPicker(void) {
    // Schedule outside Unity's PlayerLoop to avoid recursive rendering assertions.
    dispatch_after(
        dispatch_time(DISPATCH_TIME_NOW, (int64_t)(0.15 * NSEC_PER_SEC)),
        dispatch_get_main_queue(),
        ^{
            [[NSNotificationCenter defaultCenter] postNotificationName:kGalleryRequestedNotification
                                                                object:nil
                                                              userInfo:nil];
        });
}

void ARDermXRequestLiveSessionSave(
    const char* url,
    const char* jsonBody,
    const char* bearerToken,
    int requestId) {
    if (url == NULL || jsonBody == NULL) {
        return;
    }

    NSString* resolvedUrl = [NSString stringWithUTF8String:url];
    NSString* resolvedJsonBody = [NSString stringWithUTF8String:jsonBody];
    NSString* resolvedBearerToken = bearerToken != NULL
        ? [NSString stringWithUTF8String:bearerToken]
        : @"";

    dispatch_async(dispatch_get_main_queue(), ^{
        [[NSNotificationCenter defaultCenter] postNotificationName:kLiveSessionSaveRequestedNotification
                                                            object:nil
                                                          userInfo:@{
                                                              @"url": resolvedUrl,
                                                              @"jsonBody": resolvedJsonBody,
                                                              @"bearerToken": resolvedBearerToken,
                                                              @"requestId": @(requestId)
                                                          }];
    });
}

void ARDermXRequestLiveVerify(
    const char* url,
    const char* filename,
    const uint8_t* data,
    int length,
    int requestId) {
    if (url == NULL || data == NULL || length <= 0) {
        return;
    }

    NSData* payload = [NSData dataWithBytes:data length:(NSUInteger)length];
    NSString* resolvedUrl = [NSString stringWithUTF8String:url];
    NSString* resolvedFilename = filename != NULL
        ? [NSString stringWithUTF8String:filename]
        : @"live.jpg";

    dispatch_async(dispatch_get_main_queue(), ^{
        [[NSNotificationCenter defaultCenter] postNotificationName:kLiveVerifyRequestedNotification
                                                            object:payload
                                                          userInfo:@{
                                                              @"url": resolvedUrl,
                                                              @"filename": resolvedFilename,
                                                              @"requestId": @(requestId)
                                                          }];
    });
}

bool ARDermXSetDeviceTorch(bool enabled) {
    AVCaptureDevice* device = [AVCaptureDevice defaultDeviceWithMediaType:AVMediaTypeVideo];
    if (device == nil || !device.hasTorch) {
        return false;
    }

    NSError* error = nil;
    if (![device lockForConfiguration:&error]) {
        return false;
    }

    BOOL applied = NO;
    if (enabled) {
        applied = [device setTorchModeOnWithLevel:1.0 error:&error];
    } else {
        if ([device isTorchModeSupported:AVCaptureTorchModeOff]) {
            device.torchMode = AVCaptureTorchModeOff;
            applied = YES;
        }
    }

    [device unlockForConfiguration];
    return applied;
}

#ifdef __cplusplus
}
#endif
