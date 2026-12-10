import XCTest

/// Uses only app-local settings drafts. Does not connect, type remotely or save credentials.
final class SenderSettingsPresentationTests: XCTestCase {
    private var app: XCUIApplication!
    override func setUp() {
        continueAfterFailure=false
        app=XCUIApplication(bundleIdentifier:"dev.ghostkeys.sender.ios")
        app.launch()
        XCTAssertTrue(app.buttons["Settings"].waitForExistence(timeout:10))
        app.buttons["Settings"].tap()
        XCTAssertTrue(app.navigationBars["Settings"].waitForExistence(timeout:5))
    }
    override func tearDown() {
        if testRun?.hasSucceeded == false {
            let snapshot=XCTAttachment(screenshot:app.screenshot());snapshot.lifetime = .keepAlways;add(snapshot)
        }
        app.terminate();app=nil
    }
    private func assertStaysOpen(_ bar:XCUIElement,file:StaticString=#filePath,line:UInt=#line) {
        XCTAssertTrue(bar.waitForExistence(timeout:5),file:file,line:line)
        let disappeared=XCTNSPredicateExpectation(predicate:NSPredicate {_,_ in !bar.exists},object:nil)
        XCTAssertEqual(XCTWaiter.wait(for:[disappeared],timeout:2),.timedOut,"Sheet dismissed without user action",file:file,line:line)
    }
    func testHelpAndPrivacyRemainOpenAcrossRepeatedVisits() {
        for _ in 0..<3 {
            app.buttons["Help, workflows and error codes"].tap()
            let help=app.navigationBars["GhostKeys Help"];assertStaysOpen(help)
            help.buttons["Close"].tap()
            XCTAssertTrue(app.navigationBars["Settings"].waitForExistence(timeout:3))
            app.buttons["Privacy and usage metrics"].tap()
            let privacy=app.navigationBars["Privacy and metrics"];assertStaysOpen(privacy)
            privacy.buttons["Cancel"].tap()
            XCTAssertTrue(app.navigationBars["Settings"].waitForExistence(timeout:3))
        }
    }
    private func reveal(_ element:XCUIElement,up:Bool) {
        let form=app.descendants(matching:.any)["senderSettingsForm"]
        for _ in 0..<8 {
            if element.exists && element.isHittable {return}
            if up {form.swipeUp()} else {form.swipeDown()}
        }
        XCTAssertTrue(element.exists && element.isHittable,"Settings control could not be reached")
    }
    func testSettingsDraftSurvivesHelpAndPrivacyWithoutBeingSaved() {
        let field=app.textFields["settingsSSHUsername"];reveal(field,up:true)
        let original=(field.value as? String) ?? ""
        field.tap()
        let old=original==field.placeholderValue ? "" : original
        field.typeText(String(repeating:XCUIKeyboardKey.delete.rawValue,count:old.count)+"ui-draft-preserved")
        let help=app.buttons["Help, workflows and error codes"];reveal(help,up:false);help.tap()
        let helpBar=app.navigationBars["GhostKeys Help"];assertStaysOpen(helpBar);helpBar.buttons["Close"].tap()
        reveal(field,up:true);XCTAssertEqual(field.value as? String,"ui-draft-preserved")
        let privacy=app.buttons["Privacy and usage metrics"];reveal(privacy,up:false);privacy.tap()
        let privacyBar=app.navigationBars["Privacy and metrics"];assertStaysOpen(privacyBar);privacyBar.buttons["Cancel"].tap()
        reveal(field,up:true);XCTAssertEqual(field.value as? String,"ui-draft-preserved")
        app.navigationBars["Settings"].buttons["Cancel"].tap()
        app.buttons["Settings"].tap();reveal(field,up:true)
        XCTAssertTrue((field.value as? String)==original,"Cancelled draft changed active settings")
    }
    func testPrivacyCancelDoesNotApplyDraft() {
        app.buttons["Privacy and usage metrics"].tap()
        let privacy=app.navigationBars["Privacy and metrics"];XCTAssertTrue(privacy.waitForExistence(timeout:5))
        let toggle=app.descendants(matching:.any)["metricsPrivacyForm"].buttons.matching(NSPredicate(format:"label IN %@",["On","Off"])).firstMatch
        XCTAssertTrue(toggle.waitForExistence(timeout:3));let original=toggle.label;toggle.tap()
        XCTAssertNotEqual(toggle.label,original)
        privacy.buttons["Cancel"].tap()
        app.buttons["Privacy and usage metrics"].tap()
        XCTAssertTrue(privacy.waitForExistence(timeout:3));XCTAssertEqual(toggle.label,original)
        // Saving the unchanged choice must dismiss only Privacy, not Settings.
        privacy.buttons["Save"].tap()
        XCTAssertTrue(app.navigationBars["Settings"].waitForExistence(timeout:3))
    }
    func testQRScannerReturnsToTheSameUnsavedSettingsDraft() {
        let field=app.textFields["settingsSSHUsername"];reveal(field,up:true)
        field.tap();let current=(field.value as? String) ?? "";let old=current==field.placeholderValue ? "" : current
        field.typeText(String(repeating:XCUIKeyboardKey.delete.rawValue,count:old.count)+"qr-draft-preserved")
        let scan=app.buttons["scanReceiverQR"];reveal(scan,up:false)
        XCTAssertTrue(scan.waitForExistence(timeout:4));XCTAssertTrue(scan.isHittable)
        scan.tap()
        let scanner=app.navigationBars["Scan receiver QR"];assertStaysOpen(scanner)
        scanner.buttons["Cancel"].tap()
        XCTAssertTrue(app.navigationBars["Settings"].waitForExistence(timeout:3))
        reveal(scan,up:false);XCTAssertTrue(scan.isHittable)
        reveal(field,up:true);XCTAssertEqual(field.value as? String,"qr-draft-preserved")
    }

}
