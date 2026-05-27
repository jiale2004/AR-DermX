//
//  Exposes Unity native helpers to Swift when UnityFramework is linked.
//

#import <Foundation/Foundation.h>

#if __has_include(<UnityFramework/UnityFramework.h>)
#import <UnityFramework/UnityFramework.h>

void ARDermXConfigureUnityExecuteHeader(UnityFramework *framework);

#endif
