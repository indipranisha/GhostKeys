import Foundation
import Security

private enum SecretStore {
    static func read(_ key: String) -> String {
        let query: [String: Any] = [kSecClass as String: kSecClassGenericPassword,
                                    kSecAttrService as String: "dev.ghostkeys.sender.ios",
                                    kSecAttrAccount as String: key,
                                    kSecReturnData as String: true,
                                    kSecMatchLimit as String: kSecMatchLimitOne]
        var result: CFTypeRef?
        guard SecItemCopyMatching(query as CFDictionary, &result) == errSecSuccess,
              let data = result as? Data else { return "" }
        return String(data: data, encoding: .utf8) ?? ""
    }
    static func write(_ key: String, value: String) throws {
        let query: [String: Any] = [kSecClass as String: kSecClassGenericPassword,
                                    kSecAttrService as String: "dev.ghostkeys.sender.ios",
                                    kSecAttrAccount as String: key]
        let status: OSStatus
        if value.isEmpty {
            status = SecItemDelete(query as CFDictionary)
            guard status == errSecSuccess || status == errSecItemNotFound else { throw GhostKeysError.invalid("Keychain delete failed (\(status)).") }
            return
        }
        let update: [String: Any] = [kSecValueData as String: Data(value.utf8)]
        let changed = SecItemUpdate(query as CFDictionary, update as CFDictionary)
        if changed == errSecItemNotFound {
            var item = query
            item[kSecValueData as String] = Data(value.utf8)
            item[kSecAttrAccessible as String] = kSecAttrAccessibleWhenUnlockedThisDeviceOnly
            status = SecItemAdd(item as CFDictionary, nil)
        } else { status = changed }
        guard status == errSecSuccess else { throw GhostKeysError.invalid("Keychain save failed (\(status)). Use a properly signed Xcode build and unlock the device.") }

    }
}

final class SenderModel: ObservableObject {
    @Published var profile: ConnectionProfile
    @Published var password: String
    @Published var token: String
    @Published var text = ""
    @Published var wpm = 100
    @Published var countdownMs = 1000
    @Published var randomPauses = false
    @Published var pauseEvery = 0
    @Published var minPauseMs = 1000
    @Published var maxPauseMs = 2000
    @Published var introduceMistakes = false
    @Published var mistakeRate = 3
    @Published var batchMode=false { didSet { UserDefaults.standard.set(batchMode,forKey:"batchMode") } }
    @Published var batchSize=16 { didSet { if (2...128).contains(batchSize) { UserDefaults.standard.set(batchSize,forKey:"batchSize") } } }
    @Published var connected = false { didSet { if oldValue != connected { UsageMetrics.event(connected ? "connected" : "disconnected",branch:"sender-ios") } } }
    @Published var armed = false { didSet { if oldValue != armed && connected { UsageMetrics.event(armed ? "armed" : "disarmed",branch:"sender-ios") } } }
    @Published var sending = false
    @Published var paused = false
    @Published var sentCharacters = 0
    @Published var status = "Disconnected"
    private let queue = DispatchQueue(label: "dev.ghostkeys.ios.network")
    private let control = NSLock()
    private var stopped = false
    private var isPaused = false
    private var transport: SSHTransport?
    private var heartbeat: Timer?
    private var activeSession:String?
    private let controlQueue=DispatchQueue(label:"dev.ghostkeys.ios.control")

    init() {
        if let data = UserDefaults.standard.data(forKey: "connection"), let saved = try? JSONDecoder().decode(ConnectionProfile.self, from: data) { profile = saved }
        else { profile = ConnectionProfile() }
        password = SecretStore.read("ssh-password")
        token = SecretStore.read("receiver-token")
        wpm = UserDefaults.standard.integer(forKey: "wpm").nonzero(100)
        countdownMs = UserDefaults.standard.object(forKey: "countdown") as? Int ?? 1000
        randomPauses = UserDefaults.standard.bool(forKey: "randomPauses")
        pauseEvery = UserDefaults.standard.integer(forKey: "pauseEvery")
        minPauseMs = UserDefaults.standard.object(forKey: "minPauseMs") as? Int ?? 1000
        maxPauseMs = UserDefaults.standard.object(forKey: "maxPauseMs") as? Int ?? 2000
        introduceMistakes = UserDefaults.standard.bool(forKey: "introduceMistakes")
        mistakeRate = UserDefaults.standard.object(forKey: "mistakeRate") as? Int ?? 3
        batchMode=UserDefaults.standard.bool(forKey:"batchMode")
        batchSize=UserDefaults.standard.object(forKey:"batchSize") as? Int ?? 16
    }
    @discardableResult func applySettings(profile: ConnectionProfile, password: String, token: String) -> Bool {
        let previousProfile = self.profile, previousPassword = self.password, previousToken = self.token
        self.profile = profile; self.password = password; self.token = token
        guard save() else {
            self.profile = previousProfile; self.password = previousPassword; self.token = previousToken
            return false
        }
        return true
    }
    @discardableResult func save() -> Bool {
        guard (1...65535).contains(profile.sshPort), (1...65535).contains(profile.receiverPort),
              (1...800).contains(wpm), (0...30_000).contains(countdownMs),
              (0...10_000).contains(pauseEvery), (0...30_000).contains(minPauseMs),
              (minPauseMs...30_000).contains(maxPauseMs), (0...100).contains(mistakeRate), (2...128).contains(batchSize) else {
            status = "Check ports and timing values in Settings"
            return false
        }
        let oldPassword = SecretStore.read("ssh-password"), oldToken = SecretStore.read("receiver-token")
        do {
            try SecretStore.write("ssh-password", value: password)
            try SecretStore.write("receiver-token", value: token)
        } catch {
            try? SecretStore.write("ssh-password", value: oldPassword)
            try? SecretStore.write("receiver-token", value: oldToken)
            status = GKDiagnostic.describe(error.localizedDescription)
            return false
        }
        UserDefaults.standard.set(try? JSONEncoder().encode(profile), forKey: "connection")
        UserDefaults.standard.set(wpm, forKey: "wpm")
        UserDefaults.standard.set(countdownMs, forKey: "countdown")
        UserDefaults.standard.set(randomPauses, forKey: "randomPauses")
        UserDefaults.standard.set(pauseEvery, forKey: "pauseEvery")
        UserDefaults.standard.set(minPauseMs, forKey: "minPauseMs")
        UserDefaults.standard.set(maxPauseMs, forKey: "maxPauseMs")
        UserDefaults.standard.set(introduceMistakes, forKey: "introduceMistakes")
        UserDefaults.standard.set(mistakeRate, forKey: "mistakeRate")
        status = "Settings saved"
        return true
    }
    func connect() {
        guard !connected else { return }
        let profile = profile, password = password, token = token
        status = "Connecting…"
        queue.async { [weak self] in
            guard let self else { return }
            do {
                let candidate = try SSHTransport(profile: profile, password: password, token: token)
                self.transport = candidate
                let info = try candidate.request("heartbeat")
                DispatchQueue.main.async {
                    self.connected = true
                    self.armed = info["armed"] as? Bool ?? false
                    self.status = "Connected over SSH"
                    self.heartbeat?.invalidate()
                    self.heartbeat = Timer.scheduledTimer(withTimeInterval: 1, repeats: true) { [weak self] _ in self?.checkStatus() }
                }
            } catch {
                self.transport?.close(); self.transport = nil
                DispatchQueue.main.async { self.connected = false; self.armed = false; self.status = GKDiagnostic.describe(error.localizedDescription) }
            }
        }
    }
    func disconnect() {
        stop()
        heartbeat?.invalidate(); heartbeat = nil
        queue.async { [weak self] in
            self?.transport?.close(); self?.transport = nil
            DispatchQueue.main.async { self?.connected = false; self?.armed = false; self?.status = "Disconnected" }
        }
    }
    func setArmed(_ value: Bool) {
        if !value { stop() }
        queue.async { [weak self] in
            guard let self, let transport = self.transport else { return }
            do {
                let reply = try transport.request(value ? "arm" : "disarm")
                DispatchQueue.main.async { self.armed = reply["armed"] as? Bool ?? false }
            } catch { DispatchQueue.main.async { self.status = GKDiagnostic.describe(error.localizedDescription) } }
        }
    }
    private func checkStatus() {
        if sending { return } // Playback requests renew the lease; do not accumulate queued heartbeats.
        queue.async { [weak self] in
            guard let self, let transport = self.transport else { return }
            do {
                let info = try transport.request("heartbeat")
                DispatchQueue.main.async { self.armed = info["armed"] as? Bool ?? false; self.connected = true }
            } catch {
                self.transport?.close(); self.transport = nil
                DispatchQueue.main.async { self.connected = false; self.armed = false; self.status = GKDiagnostic.describe("Connection lost: \(error.localizedDescription)") }
            }
        }
    }
    func stop() {
        control.lock();stopped=true;isPaused=false;let session=activeSession;control.unlock()
        if let session { controlQueue.async { [weak self] in _ = try? self?.transport?.request("stop",data:["session":session]) } }
        DispatchQueue.main.async { self.paused=false }
    }
    func pauseOrResume() {
        control.lock(); isPaused.toggle(); let value = isPaused; control.unlock()
        paused = value
    }
    private func isWaiting() -> Bool { control.lock();defer{control.unlock()};return isPaused }
    private func shouldStop() -> Bool { control.lock(); defer { control.unlock() }; return stopped }
    private func delay(_ seconds: Double, transport: SSHTransport) throws {
        var remaining = seconds
        var previous = ProcessInfo.processInfo.systemUptime
        var lastHeartbeat = previous
        while true {
            control.lock(); let waiting = isPaused; let finished = stopped; control.unlock()
            if finished || (!waiting && remaining <= 0) { return }
            let now = ProcessInfo.processInfo.systemUptime
            if !waiting { remaining -= now - previous }
            previous = now
            if now - lastHeartbeat >= 1 {
                _ = try transport.request("heartbeat")
                lastHeartbeat = ProcessInfo.processInfo.systemUptime
                previous = lastHeartbeat
            }
            Thread.sleep(forTimeInterval: 0.025)
        }
    }
    func send() {
        guard connected, armed, !sending, !text.isEmpty else { return }
        let normalized = text.replacingOccurrences(of: "\r\n", with: "\n").replacingOccurrences(of: "\r", with: "\n")
        guard !normalized.unicodeScalars.contains(where: { ($0.value < 32 && $0.value != 10) || $0.value == 127 }),
              (1...800).contains(wpm), (0...30000).contains(countdownMs), (0...10000).contains(pauseEvery),
              (0...30000).contains(minPauseMs), minPauseMs<=maxPauseMs, maxPauseMs<=30000,
              (0...100).contains(mistakeRate) else { status = "Check text, speed and Humanise settings"; return }
        let wpm = wpm, countdown = countdownMs, every = pauseEvery, low = minPauseMs, high = maxPauseMs
        let random = randomPauses, errors = introduceMistakes, errorRate = mistakeRate
        let batching=batchMode,size=batchSize
        guard (2...128).contains(size) else { status="Batch size must be 2–128";return }
        control.lock(); stopped = false; isPaused = false; control.unlock()
        sentCharacters = 0; sending = true; status = "Starting…"
        queue.async { [weak self] in
            guard let self, let transport = self.transport else { return }
            var session: String?
            do {
                try self.delay(Double(countdown)/1000,transport:transport)
                if self.shouldStop() { DispatchQueue.main.async {self.sending=false};return }
                let reply = try transport.request("begin")
                session = reply["session"] as? String
                guard let session else { throw GhostKeysError.invalid("Receiver did not start a typing session") }
                self.control.lock();self.activeSession=session;self.control.unlock()
                defer {self.control.lock();self.activeSession=nil;self.control.unlock()}
                var index = 0
                var nextPause=every>0 ? (random ? Int.random(in:1...every):every):Int.max
                if batching {
                    try BatchPlayback.run(transport:transport,session:session,text:normalized,size:size,
                        options:["wpm":wpm,"frequency":every,"pause_min":low,"pause_max":high,"random_pauses":random,"mistakes":errors,"mistake_rate":errorRate],
                        stopped:{self.shouldStop()},paused:{self.isWaiting()},progress:{count in DispatchQueue.main.async {self.sentCharacters=count;self.status="Sending · \(count) characters"}})
                } else { for char in normalized.unicodeScalars.map(String.init) {
                    if self.shouldStop() { break }
                    try self.delay(0, transport: transport)
                    if self.shouldStop() { break }
                    let correction = errors && char.count == 1 && char.first?.isASCII == true && char.first?.isLetter == true && Int.random(in: 1...100) <= errorRate
                    if correction {
                        let alphabet = (char.first!.isUppercase ? Array("ABCDEFGHIJKLMNOPQRSTUVWXYZ") : Array("abcdefghijklmnopqrstuvwxyz")).filter { String($0) != char }
                        let wrong = String(alphabet.randomElement()!)
                        if wrong != char { _ = try transport.request("corrected_key", data: ["session": session, "char": char, "wrong": wrong]) }
                        else { _ = try transport.request("key", data: ["session": session, "char": char]) }
                    } else { _ = try transport.request("key", data: ["session": session, "char": char]) }
                    index += 1
                    let count = index
                    DispatchQueue.main.async { self.sentCharacters = count; self.status = "Sending · \(count) characters" }
                    let base = 60.0 / (Double(wpm) * 5.0)
                    let pause = every>0 && index==nextPause ? Double(Int.random(in:low...high))/1000:0
                    if every>0 && index==nextPause { nextPause=index+(random ? Int.random(in:1...every):every) }
                    try self.delay(base + pause, transport: transport)
                }
                }
                _ = try? transport.request("stop", data: ["session": session])
                DispatchQueue.main.async { self.sending = false; self.paused = false; self.status = self.shouldStop() ? "Stopped" : "Completed"; if self.status == "Completed" { UsageMetrics.event("typing_complete",branch:"sender-ios") } }
            } catch {
                if let session { _ = try? transport.request("stop", data: ["session": session]) }
                DispatchQueue.main.async { self.sending = false; self.paused = false; self.status = GKDiagnostic.describe("Stopped: \(error.localizedDescription)") }
            }
        }
    }
}

private extension Int { func nonzero(_ fallback: Int) -> Int { self == 0 ? fallback : self } }
