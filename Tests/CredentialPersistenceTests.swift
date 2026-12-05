import XCTest
@testable import GhostKeys_Sender

final class CredentialPersistenceTests: XCTestCase {
    func testRejectedSettingsDoNotReplaceActiveProfile() throws {
        #if targetEnvironment(simulator)
        let model = SenderModel()
        let previous = model.profile, previousPassword = model.password, previousToken = model.token
        var invalid = previous; invalid.host = "invalid-draft"; invalid.sshPort = 0
        XCTAssertFalse(model.applySettings(profile: invalid, password: "not-saved", token: "not-saved"))
        XCTAssertEqual(model.profile.host, previous.host)
        XCTAssertEqual(model.profile.sshPort, previous.sshPort)
        XCTAssertTrue(model.password == previousPassword, "Rejected settings changed the active password")
        XCTAssertTrue(model.token == previousToken, "Rejected settings changed the active token")
        XCTAssertEqual(SenderModel().profile.host, previous.host)
        #else
        throw XCTSkip("Fixture settings test is restricted to the simulator")
        #endif
    }
    func testKeychainPersistsFixtureCredentialsAndRestoresPreviousProfile() throws {
        #if targetEnvironment(simulator)
        let model = SenderModel()
        let oldProfile = model.profile, oldPassword = model.password, oldToken = model.token
        let oldCountdown = model.countdownMs
        defer {
            model.profile = oldProfile; model.password = oldPassword; model.token = oldToken; model.countdownMs = oldCountdown
            XCTAssertTrue(model.save(), model.status)
        }
        model.profile.host = "127.0.0.1"; model.profile.username = "disposable-fixture"
        model.countdownMs = 0
        model.password = "disposable-fixture-password"
        model.token = String(repeating: "f", count: 32)
        XCTAssertTrue(model.save(), model.status)
        let reloaded = SenderModel()
        XCTAssertEqual(reloaded.countdownMs, 0)
        XCTAssertEqual(reloaded.profile.host, "127.0.0.1")
        XCTAssertTrue(reloaded.password == "disposable-fixture-password", "Fixture password was not restored")
        XCTAssertTrue(reloaded.token == String(repeating: "f", count: 32), "Fixture token was not restored")
        #else
        throw XCTSkip("Fixture credential test is restricted to the simulator")
        #endif
    }
}
