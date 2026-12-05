import Foundation

/// Runs on the keyboard's main thread. Replies acknowledge proxy operations, not host-app persistence.
final class ReceiverProtocol {
    var armed = false
    var owner: String?
    var session: String?
    var lastSeen = Date.distantPast
    var revision = 0
    var characters = 0
    var words = 0
    var bytes = 0
    var inWord = false
    var insert: (String) -> Void = { _ in }
    var delete: () -> Void = {}
    var available: () -> Bool = { false }
    func stop() { session = nil; owner = nil }
    func process(_ path: String, _ data: [String: Any]) throws -> [String: Any] {
        func fail(_ message: String) -> NSError { NSError(domain: "GhostKeys", code: 1, userInfo: [NSLocalizedDescriptionKey: message]) }
        let client = data["client_id"] as? String ?? ""
        if path == "/connect" {
            guard (16...128).contains(client.count) else { throw fail("Invalid sender identity") }
            guard owner == nil || owner == client || Date().timeIntervalSince(lastSeen) >= 5 else { throw fail("Another sender is connected") }
            if owner != client || Date().timeIntervalSince(lastSeen) >= 5 { session = nil; characters = 0; words = 0; bytes = 0; inWord = false }
            owner = client
        } else {
            guard owner == client, Date().timeIntervalSince(lastSeen) < 5 else { stop(); throw fail("Sender expired; reconnect") }
        }
        lastSeen = Date()
        var reply: [String: Any] = [:]
        switch path {
        case "/connect", "/heartbeat":
            reply = ["armed":armed,"online":available(),"state_revision":revision,"version":"2.1.1","port":8765,"ip":"127.0.0.1","bytes":bytes,"features":["persistent_arming_v2","remote_arm","corrected_key","transfer_stats_v1"]]
        case "/arm": if !armed { armed = true; revision += 1 }; reply = ["armed":armed,"state_revision":revision]
        case "/disarm": if armed { armed = false; revision += 1 }; session = nil; reply = ["armed":armed,"state_revision":revision]
        case "/begin":
            guard armed, available(), session == nil else { throw fail("Arm receiver and focus a supported field before starting") }
            session = UUID().uuidString; reply["session"] = session
        case "/key", "/corrected_key":
            guard armed, available(), let session, data["session"] as? String == session else { throw fail("Session ended; start a new send") }
            let char = data["char"] as? String ?? ""
            guard char.unicodeScalars.count == 1, let scalar = char.unicodeScalars.first, scalar.value >= 32 && scalar.value != 127 || char == "\n" else { throw fail("Invalid character") }
            if path == "/corrected_key" {
                let wrong = data["wrong"] as? String ?? ""
                func letter(_ s: String) -> Bool { s.utf8.count == 1 && s.utf8.allSatisfy { (65...90).contains($0) || (97...122).contains($0) } }
                guard letter(char), letter(wrong), char != wrong else { throw fail("Correction requires different ASCII letters") }
                insert(wrong); delete()
            }
            insert(char); characters += 1; bytes += char.utf8.count
            if char.unicodeScalars.allSatisfy({ CharacterSet.whitespacesAndNewlines.contains($0) }) { inWord = false }
            else if !inWord { words += 1; inWord = true }
        case "/stop":
            guard let session, data["session"] as? String == session else { throw fail("Invalid session") }
            self.session = nil
        case "/disconnect": stop()
        default: throw fail("Unknown operation")
        }
        reply["transfer"] = ["characters":characters,"words":words,"bytes":bytes]
        return reply
    }
}
