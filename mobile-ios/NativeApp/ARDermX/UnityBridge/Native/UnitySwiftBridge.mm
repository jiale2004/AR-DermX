#import <Foundation/Foundation.h>
#import <mach-o/ldsyms.h>

#if __has_include(<UnityFramework/UnityFramework.h>)
#import <UnityFramework/UnityFramework.h>

void ARDermXConfigureUnityExecuteHeader(UnityFramework* framework) {
    [framework setExecuteHeader:&_mh_execute_header];
}
#endif
