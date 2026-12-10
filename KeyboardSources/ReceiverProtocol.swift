import Foundation
import CoreFoundation

/// Runs on the keyboard's main thread. Replies acknowledge proxy operations, not host-app persistence.
final class ReceiverProtocol {
    var armed = false
    var owner: String?
    var session: String? { didSet { if session == nil { cancelBatch() } } }
    var lastSeen = Date.distantPast
    var revision = 0
    var characters = 0
    var words = 0
    var bytes = 0
    var inWord = false
    var insert: (String) -> Void = { _ in }
    var delete: () -> Void = {}
    var available: () -> Bool = { false }
    private struct Timing: Equatable {
        let wpm: Double; let frequency: Int; let low: Int; let high: Int
        let random: Bool; let mistakes: Bool; let rate: Int
    }
    private final class Job {
        let id = UUID().uuidString; let session: String; let index: Int; let chars: [String]; let final: Bool
        var applied = 0; var state = "running"; var error: String?
        var phase = 0; var wrong: String?; var started = 0.0; var remaining = 0.0; var previous = ProcessInfo.processInfo.systemUptime
        init(_ session: String, _ index: Int, _ chars: [String], _ final: Bool) { self.session=session;self.index=index;self.chars=chars;self.final=final }
    }
    private var job: Job?
    private var timing: Timing?
    private var cursor = 0
    private var batchPaused = false
    private var nextPause: Int?
    var focusValid: () -> Bool = { true }
    private func cancelBatch() { if job?.state == "running" { job?.state = "cancelled" };batchPaused=false }
    private func batchError(_ message: String) -> NSError { NSError(domain:"GhostKeys",code:1,userInfo:[NSLocalizedDescriptionKey:message]) }
    private func integer(_ value: Any?, _ range: ClosedRange<Int>) throws -> Int {
        guard let n=value as? NSNumber, CFGetTypeID(n) != CFBooleanGetTypeID(), n.doubleValue.isFinite,
              n.doubleValue.rounded() == n.doubleValue, n.doubleValue >= Double(range.lowerBound), n.doubleValue <= Double(range.upperBound) else { throw batchError("Invalid integer batch value") }
        return n.intValue
    }
    private func parseTiming(_ data: [String:Any]) throws -> Timing {
        guard Set(data.keys) == Set(["wpm","frequency","pause_min","pause_max","random_pauses","mistakes","mistake_rate"]),
              let speed=data["wpm"] as? NSNumber, CFGetTypeID(speed) != CFBooleanGetTypeID(), speed.doubleValue.isFinite, (1...800).contains(speed.doubleValue),
              let random=data["random_pauses"] as? NSNumber, CFGetTypeID(random) == CFBooleanGetTypeID(),
              let mistakes=data["mistakes"] as? NSNumber, CFGetTypeID(mistakes) == CFBooleanGetTypeID() else { throw batchError("Invalid batch timing options") }
        let low=try integer(data["pause_min"],0...30000)
        return try Timing(wpm:speed.doubleValue,frequency:integer(data["frequency"],0...10000),low:low,high:integer(data["pause_max"],low...30000),random:random.boolValue,mistakes:mistakes.boolValue,rate:integer(data["mistake_rate"],0...100))
    }
    private func submit(_ data: [String:Any]) throws -> [String:Any] {
        guard armed, available(), let session, data["session"] as? String == session,
              let text=data["text"] as? String, (1...128).contains(text.unicodeScalars.count),
              !text.unicodeScalars.contains(where: { ($0.value<32 && $0.value != 10) || $0.value == 127 }),
              let final=data["final"] as? NSNumber, CFGetTypeID(final) == CFBooleanGetTypeID(),
              let raw=data["options"] as? [String:Any] else { throw batchError("Invalid batch or session") }
        let index=try integer(data["index"],0...Int.max);let options=try parseTiming(raw)
        guard index==cursor, job == nil || job?.state == "done", timing == nil || timing == options else { throw batchError("Invalid cursor, unfinished batch or changed timing; do not replay") }
        if timing == nil { timing=options;nextPause=options.frequency>0 ? interval(options):nil }
        let value=Job(session,index,text.unicodeScalars.map(String.init),final.boolValue);job=value
        DispatchQueue.main.async { [weak self] in self?.tick(value) }
        return snapshot(value)
    }
    private func interval(_ t: Timing) -> Int { t.random ? Int.random(in:1...t.frequency):t.frequency }
    private func snapshot(_ value: Job) -> [String:Any] {
        var result:[String:Any] = ["id":value.id,"index":value.index,"applied":value.applied,"next_index":value.index+value.applied,"state":value.state,"complete":value.state=="done","paused":batchPaused]
        if let error=value.error { result["error"]=error };return result
    }
    private func tick(_ value: Job) {
        guard job === value, value.state=="running", let options=timing else { return }
        guard owner != nil, Date().timeIntervalSince(lastSeen)<5, session==value.session, armed, available(), focusValid() else {
            value.state="cancelled";value.error="Session expired or destination focus changed; inspect acknowledged text";session=nil;return
        }
        let now=ProcessInfo.processInfo.systemUptime
        if !batchPaused { value.remaining -= (now-value.previous)*1000 };value.previous=now
        if batchPaused || value.remaining>0 { schedule(value);return }
        if value.applied==value.chars.count { value.state="done";return }
        let char=value.chars[value.applied]
        if value.phase==0 {
            value.started=now
            let letters=char.utf8.count==1 && char.utf8.allSatisfy { (65...90).contains($0) || (97...122).contains($0) }
            if options.mistakes && letters && Int.random(in:0..<100)<options.rate {
                let alphabet=char.first!.isUppercase ? "ABCDEFGHIJKLMNOPQRSTUVWXYZ":"abcdefghijklmnopqrstuvwxyz"
                value.wrong=String(alphabet.filter { String($0) != char }.randomElement()!)
                insert(value.wrong!);value.phase=1;value.remaining=80;schedule(value);return
            }
        } else if value.phase==1 { delete();value.phase=2;value.remaining=60;schedule(value);return }
        insert(char);record(char);value.applied += 1;cursor += 1;value.phase=0
        if value.final && value.applied==value.chars.count { value.state="done";return }
        value.remaining=max(0,60000/(5*options.wpm)-(now-value.started)*1000)
        if nextPause==cursor { value.remaining += Double(Int.random(in:options.low...options.high));nextPause=cursor+interval(options) }
        schedule(value)
    }
    private func schedule(_ value: Job) { let delay=batchPaused ? 0.02:max(0.001,min(0.02,value.remaining/1000));DispatchQueue.main.asyncAfter(deadline:.now()+delay) { [weak self] in self?.tick(value) } }
    private func record(_ char: String) {
        characters += 1;bytes += char.utf8.count
        if char.unicodeScalars.allSatisfy({ CharacterSet.whitespacesAndNewlines.contains($0) }) { inWord=false }
        else if !inWord { words += 1;inWord=true }
    }
    func setArmed(_ value: Bool) {
        if armed != value { armed = value; revision += 1 }
        if !value { session = nil }
    }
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
            reply = ["armed":armed,"online":available(),"state_revision":revision,"version":"2.5.0","port":8765,"ip":"127.0.0.1","bytes":bytes,"features":["persistent_arming_v2","remote_arm","corrected_key","transfer_stats_v1","humanised_batch_v2","batch_128_v1"]]
        case "/arm": setArmed(true); reply = ["armed":armed,"state_revision":revision]
        case "/disarm": setArmed(false); reply = ["armed":armed,"state_revision":revision]
        case "/begin":
            guard armed, available(), session == nil else { throw fail("Arm receiver and focus a supported field before starting") }
            cancelBatch();job=nil;timing=nil;cursor=0;nextPause=nil;batchPaused=false
            session = UUID().uuidString; reply["session"] = session
        case "/batch_submit": reply=try submit(data)
        case "/batch_status":
            guard let job, data["session"] as? String == job.session, data["id"] as? String == job.id else { throw fail("Unknown batch; inspect destination") };reply=snapshot(job)
        case "/batch_control":
            guard let session, data["session"] as? String == session, let paused=data["paused"] as? NSNumber, CFGetTypeID(paused)==CFBooleanGetTypeID() else { throw fail("Invalid pause control") }
            batchPaused=paused.boolValue;reply=["paused":batchPaused]
        case "/key", "/corrected_key":
            guard job?.state != "running" else { throw fail("Batch already active") }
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
