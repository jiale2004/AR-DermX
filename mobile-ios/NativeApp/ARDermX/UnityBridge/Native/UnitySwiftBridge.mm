#import <Foundation/Foundation.h>
#import <mach-o/ldsyms.h>
#import <UnityFramework/UnityFramework.h>

extern "C" void ARDermXConfigureUnityExecuteHeader(UnityFramework* framework) {
    [framework setExecuteHeader:&_mh_execute_header];
}
