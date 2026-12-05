import XCTest
@testable import GhostKeys_Sender

final class CredentialPersistenceTests: XCTestCase {
    func testKeychainPersistsFixtureCredentialsAndRestoresPreviousProfile() throws {
        #if targetEnvironment(simulator)
        let model = SenderModel()
        let oldProfile = model.profile, oldPassword = model.password, oldToken = model.token
        defer {
            model.profile = oldProfile; model.password = oldPassword; model.token = oldToken
            XCTAssertTrue(model.save(), model.status)
        }
        model.profile.host = "127.0.0.1"; model.profile.username = "disposable-fixture"
        model.password = "disposable-fixture-password"
        model.token = String(repeating: "f", count: 32)
        XCTAssertTrue(model.save(), model.status)
        let reloaded = SenderModel()
        XCTAssertEqual(reloaded.profile.host, "127.0.0.1")
        XCTAssertEqual(reloaded.password, "disposable-fixture-password")
        XCTAssertEqual(reloaded.token, String(repeating: "f", count: 32))
        #else
        throw XCTSkip("Fixture credential test is restricted to the simulator")
        #endif
    }
}
