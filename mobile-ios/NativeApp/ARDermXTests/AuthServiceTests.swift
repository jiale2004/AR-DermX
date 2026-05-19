import XCTest
@testable import ARDermX

/// Placeholder unit tests. Real tests should mock `URLProtocol` to exercise
/// `APIClient` without hitting the network. This stub asserts construction
/// only so the test bundle compiles cleanly inside Xcode.
final class AuthServiceTests: XCTestCase {

    func testKeychainStoreWriteReadDeleteRoundTrip() {
        let keychain = KeychainStore(service: "com.ardermx.tests")
        defer { keychain.clearToken() }

        XCTAssertTrue(keychain.writeToken("test-token"))
        XCTAssertEqual(keychain.readToken(), "test-token")
        XCTAssertTrue(keychain.clearToken())
        XCTAssertNil(keychain.readToken())
    }
}
