import XCTest
import UIKit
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


@MainActor
final class SenderEditorTests: XCTestCase {
    private var window: UIWindow!
    private var textView: UITextView!
    private var editor: SenderEditorState!
    private var clipboard: [[String: Any]] = []
    override func setUp() {
        super.setUp()
        clipboard = UIPasteboard.general.items
        window = UIWindow(frame: UIScreen.main.bounds)
        window.rootViewController = UIViewController()
        textView = UITextView(frame: window.bounds)
        window.rootViewController!.view.addSubview(textView)
        window.makeKeyAndVisible()
        textView.becomeFirstResponder()
        editor = SenderEditorState(); editor.view = textView
    }
    override func tearDown() {
        UIPasteboard.general.items = clipboard
        textView.resignFirstResponder(); window.isHidden = true
        editor = nil; textView = nil; window = nil
        super.tearDown()
    }
    func testSelectionCutCopyAndPastePreserveUnicodeAndSpacing() {
        textView.text = "Café  world\nNext line."
        textView.selectedRange = (textView.text as NSString).range(of: "world")
        editor.perform("Copy"); XCTAssertEqual(UIPasteboard.general.string, "world")
        editor.perform("Cut"); XCTAssertEqual(textView.text, "Café  \nNext line.")
        editor.perform("Paste")
        let pasted = XCTNSPredicateExpectation(predicate: NSPredicate { [weak self] _, _ in self?.textView.text == "Café  world\nNext line." }, object: nil)
        XCTAssertEqual(XCTWaiter.wait(for: [pasted], timeout: 3), .completed)
        textView.selectedRange = NSRange(location: 0, length: 0)
        editor.perform("Copy"); XCTAssertEqual(UIPasteboard.general.string, textView.text)
    }
    func testClearCanBeUndoneAndRedone() {
        let sample = "First  line\nCafé ✓."
        textView.insertText(sample)
        // A toolbar tap arrives in a separate event from keyboard input.
        RunLoop.main.run(until: Date().addingTimeInterval(0.05))
        editor.perform("Clear"); XCTAssertEqual(textView.text, "")
        RunLoop.main.run(until: Date().addingTimeInterval(0.05))
        XCTAssertTrue(editor.canUndo)
        editor.perform("Undo"); XCTAssertEqual(textView.text, sample)
        XCTAssertTrue(editor.canRedo)
        editor.perform("Redo"); XCTAssertEqual(textView.text, "")
    }
    func testPlaybackLocksAllMutatingToolbarActions() {
        textView.text = "Preserve  this\ntext."
        editor.perform("Select all")
        XCTAssertEqual(textView.selectedRange.length, (textView.text as NSString).length)
        editor.editingAllowed = false
        UIPasteboard.general.string = "Do not insert"
        for action in ["Cut", "Paste", "Undo", "Redo", "Clear"] {
            editor.perform(action)
            XCTAssertEqual(textView.text, "Preserve  this\ntext.", action)
        }
        editor.perform("Copy")
        XCTAssertEqual(UIPasteboard.general.string, "Preserve  this\ntext.")
    }
}


final class ReceiverPairingTests: XCTestCase {
    func testAndroidCompatiblePairing() throws {
        let data: [String:Any] = ["type":"ghostkeys-ssh","version":1,"ip":"192.168.1.10","username":"hid","token":String(repeating:"a",count:32)]
        let raw=String(data:try JSONSerialization.data(withJSONObject:data),encoding:.utf8)!
        let result=try ReceiverPairing.parse(raw)
        XCTAssertEqual(result.ip,"192.168.1.10");XCTAssertEqual(result.username,"hid")
        XCTAssertEqual(result.token,String(repeating:"a",count:32))
    }
    func testRejectsUnsafeAndUnsupportedPairing() throws {
        let base: [String:Any] = ["type":"ghostkeys-ssh","version":1,"ip":"192.168.1.10","username":"hid","token":String(repeating:"a",count:32)]
        let changes: [[String:Any]] = [["password":"never-import"],["version":true],["version":2],["ip":"999.1.1.1"],["ip":"host.example"],["username":"hid\ncommand"],["token":"short"],["token":String(repeating:"!",count:32)]]
        for change in changes {
            let data=base.merging(change) {_,new in new}
            let raw=String(data:try JSONSerialization.data(withJSONObject:data),encoding:.utf8)!
            XCTAssertThrowsError(try ReceiverPairing.parse(raw))
        }
        XCTAssertThrowsError(try ReceiverPairing.parse(String(repeating:"x",count:1025)))
    }
}

final class ReleaseDiscoveryTests: XCTestCase {
    func testOnlyNewerStableReleasesRaiseTheUpdateDot() {
        func release(_ version: String, prerelease: Bool = false) -> Data {
            try! JSONSerialization.data(withJSONObject: ["tag_name":version,"draft":false,"prerelease":prerelease])
        }
        XCTAssertEqual(GhostKeysUpdateState.newerRelease(release("v2.4.0"), current:"2.3.1"), "2.4.0")
        XCTAssertNil(GhostKeysUpdateState.newerRelease(release("v2.3.1"), current:"2.4.0"))
        XCTAssertNil(GhostKeysUpdateState.newerRelease(release("v2.5.0", prerelease:true), current:"2.4.0"))
        XCTAssertNil(GhostKeysUpdateState.newerRelease(release("v2.4.0-beta"), current:"2.3.1"))
    }
}
