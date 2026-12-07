import Foundation
@main struct ProtocolTests {
 static func main() throws {
    let r = ReceiverProtocol(); var output = ""
    r.insert = { output += $0 }; r.delete = { if !output.isEmpty { output.removeLast() } }; r.available = { true }
    let client = String(repeating:"a",count:32)
    func call(_ path: String, _ data: [String:Any] = [:]) throws -> [String:Any] { var d = data; d["client_id"] = client; return try r.process(path,d) }
    func rejects(_ action: () throws -> Void) { do { try action(); fatalError("Expected rejection") } catch {} }
    _ = try call("/connect")
    rejects { _ = try call("/begin") }
    _ = try call("/arm")
    let session = try call("/begin")["session"] as! String
    for c in "a  b\nc".unicodeScalars { _ = try call("/key",["session":session,"char":String(c)]) }
    _ = try call("/corrected_key",["session":session,"wrong":"z","char":"d"])
    precondition(output == "a  b\ncd")
    precondition(r.characters == 7 && r.words == 3 && r.bytes == 7)
    rejects { _ = try call("/key",["session":session,"char":"\t"]) }
    rejects { _ = try r.process("/connect",["client_id":String(repeating:"b",count:32)]) }
    _ = try call("/disarm"); rejects { _ = try call("/key",["session":session,"char":"x"]) }
    _ = try call("/arm"); _ = try call("/disconnect"); precondition(r.armed)
    _ = try call("/connect"); r.lastSeen = Date(timeIntervalSinceNow:-6)
    rejects { _ = try call("/heartbeat") }
    precondition(r.owner == nil)
    let localState = ReceiverProtocol()
    localState.setArmed(true)
    precondition(localState.armed && localState.revision == 1)
    localState.session = "fixture"
    localState.setArmed(false)
    precondition(!localState.armed && localState.session == nil && localState.revision == 2)
    print("PASS: receiver protocol spaces/newlines/correction/counters/arming/owner/lease/session rejection")
 }
}
