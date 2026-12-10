import SwiftUI
import Security

@main
struct GhostKeysReceiverApp: App {
    var body: some Scene { WindowGroup { ReceiverHome() } }
}
private struct ReceiverHome: View {
    @StateObject private var updates = GhostKeysUpdateState()
    @State private var sample = ""
    @State private var relay = ""
    @State private var token = ""
    @State private var notice = ""
    @State private var probe = RelayProbe()
    @State private var showSettings = false
    @State private var showAbout = false
    @State private var checked = false
    private let teal = Color(red: 8/255, green: 126/255, blue: 116/255)
    private var version: String { Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? "—" }
    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 10) {
                    HStack(spacing: 8) {
                        GhostKeysMark().frame(width: 52, height: 52)
                        VStack(alignment: .leading, spacing: 2) {
                            Text("GhostKeys").font(.title3.bold())
                            Text("Receiver | v\(version)").font(.caption).foregroundStyle(.secondary)
                        }
                        Spacer(minLength: 0)
                        Button { showSettings = true } label: { Image(systemName: "gearshape.fill").frame(width: 44, height: 44) }
                            .foregroundStyle(Color.gray).accessibilityLabel("Settings")
                        Button { showAbout = true } label: { ZStack(alignment: .topTrailing) { Image(systemName: "info.circle.fill").frame(width: 44, height: 44); if updates.available != nil { Circle().fill(Color.green).frame(width: 7, height: 7) } } }
                            .foregroundStyle(Color(red: 0.47, green: 0.32, blue: 0.70)).accessibilityLabel("About")
                    }.font(.system(size: 23, weight: .medium))
                    card {
                        Label("Connection", systemImage: "network").font(.subheadline.bold())
                        Text(checked ? "Relay: Last check passed" : "Relay: Not checked")
                            .font(.caption.weight(.semibold)).foregroundStyle(checked ? Color.green : Color.secondary)
                            .padding(.horizontal, 12).padding(.vertical, 8).frame(maxWidth: .infinity)
                            .background((checked ? Color.green : Color.secondary).opacity(0.08), in: Capsule())
                        Text("Select GhostKeys Keyboard in the target text field to connect, arm and receive text.").font(.caption).foregroundStyle(.secondary)
                        HStack {
                            Button { notice = "Checking relay…"; probe.check(relay, token: token) { notice = $0; checked = $0.hasPrefix("Relay verified") } } label: { Label("Check relay access", systemImage: "network") }
                            Button(action: copySettings) { Label("Copy relay settings", systemImage: "doc.on.doc") }
                        }.font(.caption).buttonStyle(.bordered).controlSize(.small)
                        if !notice.isEmpty { HStack {
                            Text(notice).textSelection(.enabled)
                            Button { UIPasteboard.general.string = notice } label: { Image(systemName: "doc.on.doc").frame(width: 44, height: 44) }.accessibilityLabel("Copy complete status or error")
                        }.font(.caption).foregroundStyle(.secondary).accessibilityLabel(notice) }
                    }
                    card {
                        Label("Keyboard preview", systemImage: "keyboard").font(.subheadline.bold())
                        Text("Add GhostKeys Keyboard in iOS Settings, enable Full Access, and select it with the globe key.").font(.caption).foregroundStyle(.secondary)
                        TextEditor(text: $sample).frame(minHeight: 120).padding(6)
                            .background(Color(uiColor: .tertiarySystemFill), in: RoundedRectangle(cornerRadius: 8))
                            .accessibilityLabel("Keyboard preview text")
                    }
                    card {
                        Label("Setup", systemImage: "checkmark.shield").font(.subheadline.bold())
                        Text("Enter your relay URL and keyboard token in Settings. Check access, copy the settings, then use Paste relay and Network in GhostKeys Keyboard. Your Mac or Linux relay supplies the SSH login.").font(.caption).foregroundStyle(.secondary)
                        Link("Installation and permissions", destination: URL(string: "https://github.com/indipranisha/GhostKeys/wiki/Installation-iOS-Receiver")!).font(.caption)
                    }
                }.padding(16)
            }.background(Color(uiColor: .systemGroupedBackground)).toolbar(.hidden, for: .navigationBar)
                .sheet(isPresented: $showSettings) { ReceiverSettings(relay: relay, token: token) { relay = $0; token = $1; checked = false; notice = "Settings ready. Check relay access before copying." } }
                .sheet(isPresented: $showAbout) { GhostKeysAboutSheet(role: "Receiver").environmentObject(updates) }
                .onAppear { updates.check();UsageMetrics.event("app_open",branch:"receiver-ios") }
        }.tint(teal)
    }
    private func copySettings() {
        guard let url = URL(string: relay), url.scheme == "https", url.host != nil,
              url.user == nil, url.password == nil, url.query == nil, url.fragment == nil,
              (url.path.isEmpty || url.path == "/"), token.count >= 32,
              !token.contains("\r"), !token.contains("\n"),
              let data = try? JSONSerialization.data(withJSONObject: ["relay_url":relay,"token":token]),
              let text = String(data:data, encoding:.utf8) else { notice = "Enter the HTTPS relay root URL and keyboard token in Settings"; return }
        UIPasteboard.general.setItems([["public.utf8-plain-text":text]], options: [.localOnly:true,.expirationDate:Date().addingTimeInterval(120)])
        notice = "Copied privately for 2 minutes. Paste only into GhostKeys Keyboard."
    }
    private func card<Content: View>(@ViewBuilder content: () -> Content) -> some View {
        VStack(alignment: .leading, spacing: 10, content: content).padding(14).frame(maxWidth: .infinity, alignment: .leading)
            .background(Color(uiColor: .secondarySystemGroupedBackground), in: RoundedRectangle(cornerRadius: 14))
            .overlay(RoundedRectangle(cornerRadius: 14).stroke(Color(uiColor: .separator).opacity(0.35), lineWidth: 0.5))
    }
}
private enum SettingsSheet: String, Identifiable {
    case help, privacy
    var id: String { rawValue }
}

private struct ReceiverSettings: View {
    @Environment(\.dismiss) private var dismiss
    @State private var relay: String
    @State private var token: String
    @State private var visible = false
    @State private var error = ""
    @State private var presentedSheet:SettingsSheet?
    let save: (String,String) -> Void
    init(relay: String, token: String, save: @escaping (String,String) -> Void) {
        _relay = State(initialValue: relay); _token = State(initialValue: token); self.save = save
    }
    var body: some View {
        NavigationStack {
            Form {
                HelpPrivacySection(onHelp:{present(.help)},onPrivacy:{present(.privacy)})
                ProfilePicker(values:{["relay_url":relay,"token":token]},choose:{v in relay=v["relay_url"] ?? "";token=v["token"] ?? ""})
                Section("Network relay") {
                    TextField("HTTPS relay root URL", text: $relay).accessibilityIdentifier("settingsRelayURL").keyboardType(.URL).textInputAutocapitalization(.never).autocorrectionDisabled()
                    HStack {
                        Group { if visible { TextField("Keyboard relay token", text: $token) } else { SecureField("Keyboard relay token", text: $token) } }.textInputAutocapitalization(.never).autocorrectionDisabled()
                        Button { visible.toggle() } label: { Image(systemName: visible ? "eye.slash" : "eye").frame(width: 44, height: 44) }.buttonStyle(.plain).accessibilityLabel(visible ? "Hide token" : "Show token")
                    }
                    Text("Settings stay in memory until you close this app. Copy them into GhostKeys Keyboard to enable remote typing; the clipboard copy expires after two minutes.").font(.caption).foregroundStyle(.secondary)
                }
                if !error.isEmpty { Text(error).foregroundStyle(.red).font(.caption) }
            }.scrollDismissesKeyboard(.interactively).accessibilityIdentifier("receiverSettingsForm").navigationTitle("Settings").navigationBarTitleDisplayMode(.inline)
                .toolbar {
                    ToolbarItem(placement: .cancellationAction) { Button { dismiss() } label: { Image(systemName: "xmark").foregroundStyle(.red) }.accessibilityLabel("Cancel settings") }
                    ToolbarItem(placement: .confirmationAction) { Button("Save") {
                        guard let url = URL(string: relay), url.scheme == "https", url.host != nil, url.user == nil, url.password == nil, url.query == nil, url.fragment == nil, (url.path.isEmpty || url.path == "/"), token.count >= 32, !token.contains("\r"), !token.contains("\n") else { error = "Enter a trusted HTTPS root URL and keyboard token of at least 32 characters"; return }
                        save(relay,token); dismiss()
                    } }
                }
        }
        .sheet(item:$presentedSheet) { destination in
            switch destination {
            case .help:KnowledgebaseView()
            case .privacy:MetricsPrivacyView()
            }
        }
    }
    private func present(_ destination:SettingsSheet) {
        guard presentedSheet==nil else { return }
        presentedSheet=destination
    }
}

private struct GhostKeysAboutSheet: View {
    @EnvironmentObject private var updates: GhostKeysUpdateState
    @Environment(\.openURL) private var openURL
    @Environment(\.dismiss) private var dismiss
    let role: String
    private var version: String { Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? "—" }
    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    HStack(spacing: 12) {
                        GhostKeysMark().padding(6).frame(width: 64, height: 64).background(Color(uiColor: .secondarySystemGroupedBackground), in: RoundedRectangle(cornerRadius: 12))
                        VStack(alignment: .leading, spacing: 3) {
                            Text("GhostKeys").font(.title3.bold())
                            Text("\(role) | v\(version)").font(.caption).foregroundStyle(.secondary)
                        }
                        Spacer()
                        Button { dismiss() } label: { Image(systemName: "xmark").font(.headline).frame(width: 44, height: 44) }
                            .foregroundStyle(.red).accessibilityLabel("Close About")
                    }
                    Text("GhostKeys - Sent text remotely. Effortlessly!").font(.subheadline)
                    HStack(spacing: 3) { Text("Created with ❤️ by"); Link("Prateek Dubey", destination: URL(string: "http://prateekdubey.in")!) }.font(.footnote)
                    Link("Developer on LinkedIn", destination: URL(string: "https://www.linkedin.com/in/progressiveprateek/")!).font(.footnote)
                    HStack {
                        Link(destination: URL(string: "https://github.com/indipranisha/GhostKeys")!) { Label("Repository", systemImage: "arrow.up.right.square") }
                        Button { if updates.available != nil { openURL(URL(string: "https://github.com/indipranisha/GhostKeys/releases/latest")!) } else { updates.check(force: true) } } label: { Label(updates.available == nil ? "Check updates" : "Update", systemImage: "arrow.triangle.2.circlepath") }.disabled(updates.checking)
                    }.font(.footnote).buttonStyle(.bordered).controlSize(.small)
                    Text(updates.message).font(.caption).foregroundStyle(.secondary)
                    Text("iOS updates require an Apple-signed installation. Development builds expire when their provisioning profile expires.").font(.caption).foregroundStyle(.secondary)
                }.padding(20)
            }.background(Color(uiColor: .systemGroupedBackground))
                .toolbar(.hidden, for: .navigationBar)
        }.tint(Color(red: 8/255, green: 126/255, blue: 116/255))
    }
}
private struct GhostKeysMark: View {
    private var image: UIImage {
        UIImage(named: "GhostKeysLogo") ?? UIImage(contentsOfFile: Bundle.main.path(forResource: "ghostkeys-logo", ofType: "png") ?? "") ?? UIImage()
    }
    var body: some View {
        Image(uiImage: image).resizable().scaledToFit()
            .shadow(color: .black.opacity(0.10), radius: 5, x: 0, y: 3).accessibilityHidden(true)
    }
}

final class GhostKeysUpdateState: ObservableObject {
    @Published var available: String?
    @Published var message = "Updates are checked through public GitHub."
    @Published var checking = false
    private var lastCheck = Date.distantPast
    static func newerRelease(_ data: Data, current: String) -> String? {
        func parts(_ value: String) -> [Int]? {
            let clean = value.hasPrefix("v") ? String(value.dropFirst()) : value
            let values = clean.split(separator: ".", omittingEmptySubsequences: false)
            guard values.count == 3, values.allSatisfy({ !$0.isEmpty && $0.utf8.allSatisfy { (48...57).contains($0) } }) else { return nil }
            let numbers = values.compactMap { Int($0) }
            return numbers.count == 3 ? numbers : nil
        }
        guard data.count <= 262144, let item = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
              item["draft"] as? Bool == false, item["prerelease"] as? Bool == false,
              let tag = item["tag_name"] as? String, let remote = parts(tag), let local = parts(current),
              local.lexicographicallyPrecedes(remote) else { return nil }
        return tag.hasPrefix("v") ? String(tag.dropFirst()) : tag
    }
    func check(force: Bool = false) {
        guard !checking, force || Date().timeIntervalSince(lastCheck) >= 900 else { return }
        checking = true; lastCheck = Date(); message = "Checking for updates…"
        let config = URLSessionConfiguration.ephemeral
        config.timeoutIntervalForRequest = 10; config.httpCookieStorage = nil; config.urlCache = nil
        let session = URLSession(configuration: config)
        var request = URLRequest(url: URL(string: "https://api.github.com/repos/indipranisha/GhostKeys/releases/latest")!)
        request.setValue("application/vnd.github+json", forHTTPHeaderField: "Accept")
        session.dataTask(with: request) { [weak self] data, response, error in
            DispatchQueue.main.async {
                guard let self else { return }
                self.checking = false
                if error == nil, (response as? HTTPURLResponse)?.statusCode == 200, let data, data.count <= 262144 {
                    let current = Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? "0.0.0"
                    self.available = Self.newerRelease(data, current: current)
                    self.message = self.available.map { "Version \($0) is available." } ?? "Up to date."
                } else { self.message = "Could not check updates. Try again when Internet access is available." }
                session.finishTasksAndInvalidate()
            }
        }.resume()
    }
}

struct NamedProfile: Codable, Identifiable {
    var id: String = UUID().uuidString
    var alias: String
    var values: [String:String]
}
enum NamedProfileVault {
    static let service = "dev.ghostkeys.named-profiles"
    static func load() throws -> [NamedProfile] {
        let q:[String:Any] = [kSecClass as String:kSecClassGenericPassword,kSecAttrService as String:service,kSecAttrAccount as String:"profiles",kSecReturnData as String:true]
        var result:CFTypeRef?
        let status=SecItemCopyMatching(q as CFDictionary,&result)
        if status == errSecItemNotFound { return [] }
        guard status == errSecSuccess,let data=result as? Data else { throw NSError(domain:"GK-STORE-1009",code:Int(status)) }
        let profiles=try JSONDecoder().decode([NamedProfile].self,from:data)
        try validate(profiles);return profiles
    }
    static func validate(_ profiles:[NamedProfile]) throws {
        guard profiles.count<=50,Set(profiles.map{$0.id}).count==profiles.count,
            Set(profiles.map{$0.alias.lowercased()}).count==profiles.count,
            profiles.allSatisfy({UUID(uuidString:$0.id) != nil && (1...60).contains($0.alias.count) && !$0.alias.unicodeScalars.contains(where:{$0.value<32})}) else { throw NSError(domain:"GK-PROFILE-1011",code:1) }
    }
    static func write(_ profiles:[NamedProfile]) throws {
        try validate(profiles)
        let data=try JSONEncoder().encode(profiles)
        guard data.count<=131072 else { throw NSError(domain:"GK-PROFILE-1011",code:2) }
        let q:[String:Any] = [kSecClass as String:kSecClassGenericPassword,kSecAttrService as String:service,kSecAttrAccount as String:"profiles"]
        let status=SecItemUpdate(q as CFDictionary,[kSecValueData as String:data] as CFDictionary)
        if status == errSecItemNotFound {
            var add=q;add[kSecValueData as String]=data;add[kSecAttrAccessible as String]=kSecAttrAccessibleWhenUnlockedThisDeviceOnly
            let created=SecItemAdd(add as CFDictionary,nil)
            guard created == errSecSuccess else { throw NSError(domain:"GK-STORE-1009",code:Int(created)) }
        } else if status != errSecSuccess { throw NSError(domain:"GK-STORE-1009",code:Int(status)) }
    }
}
private struct ProfilePicker: View {
    @State private var profiles:[NamedProfile] = []
    @State private var selected:String? = nil
    @State private var alias = ""
    @State private var visible = false
    @State private var failure = ""
    let values: ()->[String:String]
    let choose: ([String:String])->Void
    var body: some View {
        Section("Named connection profiles") {
            Picker("Saved profile",selection:$selected) {
                Text("New profile").tag(String?.none)
                ForEach(profiles) { p in Text(p.alias).tag(Optional(p.id)) }
            }.onChange(of:selected) { id in
                if let p=profiles.first(where:{$0.id==id}) { alias=p.alias;choose(p.values) } else { alias="" }
            }
            TextField("Alias",text:$alias).textInputAutocapitalization(.words)
            HStack {
                Button("Save profile") {
                    let clean=alias.trimmingCharacters(in:.whitespacesAndNewlines)
                    guard (1...60).contains(clean.count), !clean.unicodeScalars.contains(where:{$0.value<32}),
                          !profiles.contains(where:{$0.id != selected && $0.alias.lowercased()==clean.lowercased()}),profiles.count<50 || selected != nil else { failure="GK-PROFILE-1011 · Use a unique alias (1–60 characters), maximum 50 profiles.";return }
                    let next=NamedProfile(id:selected ?? UUID().uuidString,alias:clean,values:values())
                    let updated=profiles.filter{$0.id != next.id}+[next]
                    do { try NamedProfileVault.write(updated);profiles=updated;selected=next.id;failure="" } catch { failure="GK-STORE-1009 · Unlock protected storage and retry." }
                }
                Button("Delete",role:.destructive) {
                    guard let id=selected else { return }
                    let updated=profiles.filter{$0.id != id}
                    do { try NamedProfileVault.write(updated);profiles=updated;selected=nil;failure="" } catch { failure="GK-STORE-1009 · Could not delete protected profile." }
                }.disabled(selected==nil)
            }.buttonStyle(.bordered)
            Toggle("Show saved app secrets",isOn:$visible).toggleStyle(LabeledSliderStyle())
            if visible,let p=profiles.first(where:{$0.id==selected}) {
                ForEach(p.values.keys.filter{$0=="password" || $0=="token"}.sorted(),id:\.self) { key in Text("\(key.capitalized): \(p.values[key] ?? "")").font(.caption).textSelection(.enabled) }
            }
            Text("Selection fills this draft; Settings Save applies it. Profiles are protected by Keychain. Delete does not remove a server account.").font(.caption).foregroundStyle(.secondary)
            if !failure.isEmpty { Text(failure).font(.caption).foregroundStyle(.red) }
        }.onAppear { do { profiles=try NamedProfileVault.load() } catch { failure="GK-STORE-1009 · Unlock protected storage and retry." } }
    }
}

private struct HelpTopic:Decodable,Identifiable {
    var title:String
    var body:String
    var id:String { title }
}
private struct KnowledgebaseView:View {
    @Environment(\.dismiss) private var dismiss
    @State private var search=""
    private var topics:[HelpTopic] { (try? JSONDecoder().decode([HelpTopic].self,from:Data(Self.source.utf8))) ?? [] }
    var body:some View {
        NavigationStack {
            List(topics.filter{search.isEmpty || ($0.title+" "+$0.body).localizedCaseInsensitiveContains(search)}) { topic in
                DisclosureGroup(topic.title) { Text(topic.body).font(.subheadline).textSelection(.enabled).padding(.vertical,8) }
            }.searchable(text:$search,prompt:"Search help or error code").navigationTitle("GhostKeys Help")
                .toolbar { ToolbarItem(placement:.cancellationAction) { Button("Close"){dismiss()} } }
        }
    }
    private static let source = #"[{"title": "Start here", "body": "Install the Sender on the machine containing your text, and the Receiver on the typing destination. Both must be running. Use a trusted reachable network. Keep tokens private. Desktop SSH is provided by the OS; Android Receiver includes its own SSH service. iOS Receiver uses its documented relay and keyboard extension, not an unrestricted system keyboard."}, {"title": "Connect and pair", "body": "Start the receiver and its SSH service. Copy its current IP, SSH port, receiver port, SSH username and token to Sender Settings, or scan a supported pairing QR. Enter the SSH password privately. Confirm the host-key fingerprint against the destination. A connected indicator changes only after acknowledgement."}, {"title": "Safe typing", "body": "Open a blank disposable field, arm the receiver, paste text in the sender, choose the countdown, then Start. Green highlighting is acknowledged text. Pause retains the cursor; Resume continues that session. Stop or Disarm interrupts playback. After a lost acknowledgement inspect the destination before restarting; do not replay blindly."}, {"title": "Timing, Humanise and Batch", "body": "WPM uses five characters per word. Timing controls speed 1–800 WPM and countdown in milliseconds. Humanise controls pauses and corrected mistakes. Interval 0 disables pauses. Batch size defaults to 16 and accepts 2–128. The receiver applies pacing and Humanise without a network round trip per character. Older receivers advertising only the earlier feature remain capped at 64. Humanise values are retained when their editing controls are disabled in Batch mode."}, {"title": "Named connection profiles", "body": "Open Settings → Profiles. A profile alias identifies a saved connection; it does not create an OS account. Save stores endpoints and usernames as metadata and supported secrets in protected storage. Selection fills a draft. Desktop and Sender Settings Save applies it; Android Receiver asks for explicit Apply after its services are stopped. Cancel leaves active settings unchanged. Reveal shows app-stored secrets; a receiver cannot recover system passwords or turn a password hash into plaintext. Delete removes the named copy, not a server account or separately saved active credentials."}, {"title": "Text editing and counters", "body": "Cut, Copy, Paste, Select all, Undo, Redo and Clear operate on the editor. Editing is blocked while playback owns a snapshot. Counts describe the editor, while transfer statistics describe acknowledged output. A correction backspace is not counted as final source text. Compare line breaks, repeated spaces and Unicode as well as word counts."}, {"title": "Permissions and platform limits", "body": "macOS Receiver needs Accessibility permission for its installed application/runtime. Linux typing depends on the supported session/backend; Wayland may require its documented input permissions. Windows secure desktops are restricted. Android requires selecting GhostKeys Keyboard and local-network access where requested. iOS Keyboard requires Full Access for its relay; secure fields and apps can reject third-party keyboards. Network mode is not a firmware USB HID device."}, {"title": "Troubleshooting workflow", "body": "First check reachability and IP, then the SSH port, login, forwarding destination, token and finally the typing permission/focus. A successful SSH login does not prove the receiver HTTP port is running. A VPN, client-isolated hotspot or stale IP can block local traffic. Address already in use refers to the sender local port; stop duplicate applications before changing server settings."}, {"title": "Privacy and diagnostics", "body": "Usage metrics are opt-in and best-effort. Offline collection must not delay typing or display analytics errors. Typed text, clipboard, passwords, tokens, host addresses and raw exception messages are excluded. Copy a diagnostic code rather than secrets. Never publish a QR/token or disable host-key verification to troubleshoot."}, {"title": "Updates and testing", "body": "Save editor text, stop and disconnect before an update. Keep local source changes; do not discard them to force an update. Test exact text, pause/resume, Stop, Disarm, reconnect and profile persistence on each affected platform. Consult the current release verification record for platform-specific validation and known limits."}, {"title": "Keyboard shortcuts", "body": "Desktop uses Command on macOS and Ctrl on Windows/Linux.\n,: Settings\ni: About\nShift-H: Help\nq: Quit\nk: Connect\nShift-K: Disconnect\nr: Arm\nShift-R: Disarm\nx: Cut\nc: Copy\nv: Paste\na: Select all\nz: Undo\nShift-Z: Redo\nShift-BackSpace: Clear\n1: Timing\n2: Humanise\n3: Batch\nReturn: Start / Resume\np: Pause\nperiod: Stop\nEscape cancels the front dialog; in the main Sender it stops playback. Mobile uses its on-screen controls."}, {"title": "GK-NET-1001 · Connection unreachable", "body": "Check the receiver address, Wi-Fi, VPN local-network rules and SSH port. Test SSH separately before changing credentials."}, {"title": "GK-AUTH-1002 · SSH authentication failed", "body": "Verify the SSH username and password or key for this destination. Do not share secrets in screenshots."}, {"title": "GK-NET-1003 · Forwarding refused", "body": "Start the receiver on its configured port. The SSH service must allow forwarding to that loopback port. Do not enable unrestricted forwarding."}, {"title": "GK-PORT-1004 · Local port occupied", "body": "Stop the other sender or select an unused Local Port. The Receiver Port is a separate destination setting."}, {"title": "GK-TOKEN-1005 · Receiver token rejected", "body": "Copy the current receiver token privately, save the sender settings, and reconnect. Refreshing a token invalidates old clients."}, {"title": "GK-FOCUS-1006 · Typing destination unavailable", "body": "Select a disposable editable field. Grant the platform typing permission and check focus before resuming."}, {"title": "GK-BATCH-1007 · Uncertain typing acknowledgement", "body": "Stop and compare the destination with the acknowledged highlight. Never automatically resend an uncertain batch."}, {"title": "GK-UPDATE-1008 · Update blocked", "body": "Disconnect and stop typing. Preserve local edits and verify the checkout role. Never discard local changes to force an update."}, {"title": "GK-STORE-1009 · Protected storage unavailable", "body": "Unlock the OS credential store or install its supported backend. GhostKeys will not save secrets as plaintext."}, {"title": "GK-INPUT-1010 · Invalid settings", "body": "Use an IPv4 receiver address. Check whole-number limits: WPM 1–800, batch 2–128, ports 1–65535. Saved preferences are not replaced until Save."}, {"title": "GK-PROFILE-1011 · Connection profile unavailable", "body": "Use a unique alias. Unlock protected storage, then retry. Removing a profile removes its saved secrets, not an operating-system account."}, {"title": "GK-SESSION-1012 · Typing session already active", "body": "Stop or disconnect the sender before starting another send. Do not create a second session or replay text."}, {"title": "GK-SESSION-1013 · Typing session ended", "body": "Stop and inspect the last acknowledged text. Reconnect, reselect the target and arm before explicitly starting a new session."}, {"title": "GK-INTERNAL-1099 · Unexpected application error", "body": "Stop typing, copy the redacted diagnostic code, and report the platform and reproduction steps. Do not include tokens or text to send."}, {"title": "GK-HOSTKEY-1014 · SSH host public key", "body": "QR pairing does not import SSH trust. Verify the host public key directly on the receiver machine and enter the complete public-key line in Sender Settings. A SHA256 fingerprint alone is not the public key. A missing or changed key is separate from a rejected Receiver token. Never disable verification or paste a private key."}]"#
}
/// Form sections describe rows only; their stable Settings owner presents sheets.
private struct HelpPrivacySection:View {
    let onHelp: () -> Void
    let onPrivacy: () -> Void
    var body:some View {
        Section("Help and privacy") {
            Button(action:onHelp) { Label("Help, workflows and error codes",systemImage:"questionmark.circle") }
                .accessibilityIdentifier("openSettingsHelp")
            Button(action:onPrivacy) { Label("Privacy and usage metrics",systemImage:"hand.raised") }
                .accessibilityIdentifier("openSettingsPrivacy")
        }.buttonStyle(.borderless)
    }
}
private struct MetricsPrivacyView:View {
    @Environment(\.dismiss) private var dismiss
    @State private var consent=UserDefaults.standard.bool(forKey:"usageMetricsConsent")
    var body:some View {
        NavigationStack {
            Form {
                Toggle("Share optional usage metrics",isOn:$consent).toggleStyle(LabeledSliderStyle())
                Text("Optional random identifiers, usage events and error codes are processed by the GhostKeys hosted collector and Google Analytics. Hosting processes normal connection metadata. No editor text, clipboard contents, login credentials, receiver tokens or destination addresses are included in events. Off by default. Offline events are dropped without interrupting typing. Read the full notice at https://ghostkeys.prateekdubey.in/privacy-apps.html. Save applies your choice; Cancel keeps it unchanged.").font(.footnote).foregroundStyle(.secondary)
                Text("Opting out stops future events and removes the local random identifier. An event already in flight cannot be recalled. Previously processed events follow the configured Google Analytics retention settings.").font(.caption).foregroundStyle(.secondary)
            }.accessibilityIdentifier("metricsPrivacyForm").navigationTitle("Privacy and metrics").navigationBarTitleDisplayMode(.inline)
                .toolbar {
                    ToolbarItem(placement:.cancellationAction){Button("Cancel"){dismiss()}}
                    ToolbarItem(placement:.confirmationAction){Button("Save"){
                        let defaults=UserDefaults.standard
                        if consent {
                            if !defaults.bool(forKey:"usageMetricsConsent") || defaults.string(forKey:"usageMetricsID")==nil {
                                defaults.set(UUID().uuidString.replacingOccurrences(of:"-",with:"").lowercased(),forKey:"usageMetricsID")
                            }
                        } else {defaults.removeObject(forKey:"usageMetricsID")}
                        defaults.set(consent,forKey:"usageMetricsConsent");dismiss()
                    }}
                }
        }
    }
}

enum GKDiagnostic {
    static func describe(_ message:String)->String {
        let s=message.lowercased()
        // Match known local validation and server codes before generic keywords.
        if s.contains("trusted ssh host public key is required") { return "GK-HOSTKEY-1014 · Add the receiver’s verified SSH host public key in Settings. The QR does not include it." }
        if s.contains("trusted ssh host public key is invalid") { return "GK-HOSTKEY-1014 · Enter the complete verified SSH public-key line, not its fingerprint or a private key." }
        if s.contains("host key differs") { return "GK-HOSTKEY-1014 · The receiver’s SSH host key changed. Verify its identity before updating Settings." }
        if s == "ssh username is required." { return "GK-INPUT-1010 · Enter the SSH username in Settings." }
        if s == "ssh password is required." { return "GK-INPUT-1010 · Enter the SSH password privately in Settings." }
        if s == "receiver token format is invalid." { return "GK-TOKEN-1005 · Enter the complete current receiver token without spaces or line breaks." }
        // Preserve explicit server classification without echoing its private message.
        if s.hasPrefix("gk-auth-1002") { return "GK-AUTH-1002 · Check this destination’s SSH credentials privately." }
        if s.hasPrefix("gk-input-1010") { return "GK-INPUT-1010 · Check required fields and numeric limits in Settings." }
        if s.contains("already active") || s.contains("another sender") { return "GK-SESSION-1012 · Typing session already active. Stop or disconnect before starting again." }
        if s.contains("session ended") || s.contains("sender expired") { return "GK-SESSION-1013 · Typing session ended. Inspect acknowledged text before reconnecting and starting again." }
        if s.contains("address already in use") { return "GK-PORT-1004 · Stop the duplicate sender or choose a free Local Port." }
        if s.contains("forward") || s.contains("administratively prohibited") { return "GK-NET-1003 · Check the receiver port and SSH loopback forwarding." }
        if s.contains("authenticat") || s.contains("password") { return "GK-AUTH-1002 · Check this destination's SSH credentials privately." }
        if s.contains("token") || s.contains("unauthorized") { return "GK-TOKEN-1005 · Copy the current receiver token privately and reconnect." }
        if s.contains("acknowledg") || s.contains("ambiguous") { return "GK-BATCH-1007 · Inspect the acknowledged destination before restarting. Never replay blindly." }
        if s.contains("keychain") { return "GK-STORE-1009 · Unlock protected storage and retry." }
        if s.contains("focus") { return "GK-FOCUS-1006 · Check permission and focus on the destination." }
        if s.contains("timed out") || s.contains("connection") || s.contains("unreachable") { return "GK-NET-1001 · Check network, receiver address, port and local access." }
        if s.contains("invalid") || s.contains("must") || s.contains("required") { return "GK-INPUT-1010 · Check settings and numeric limits before Save." }
        return "GK-INTERNAL-1099 · Stop typing and report the steps with this code."
    }
}
final class MetricsNetworkPolicy: NSObject, URLSessionTaskDelegate, @unchecked Sendable {
    func urlSession(_ session: URLSession, task: URLSessionTask, willPerformHTTPRedirection response: HTTPURLResponse, newRequest request: URLRequest, completionHandler: @escaping (URLRequest?) -> Void) {
        completionHandler(nil) // Never forward a consent identifier to a redirected host.
    }
}
enum UsageMetrics {
    private static let endpoint="https://ghostkeys.prateekdubey.in/telemetry/index.php"
    private static var last=Date.distantPast
    static func event(_ event:String,branch:String,code:String?=nil) {
        guard Thread.isMainThread, !endpoint.isEmpty, UserDefaults.standard.bool(forKey:"usageMetricsConsent"),
            ["app_open","connected","disconnected","armed","disarmed","typing_complete","coded_failure"].contains(event),Date().timeIntervalSince(last)>3,
            let id=UserDefaults.standard.string(forKey:"usageMetricsID"), id.range(of:"^[a-f0-9]{32}$",options:.regularExpression) != nil,let url=URL(string:endpoint),url.scheme=="https",url.user==nil,url.password==nil else { return }
        var value:[String:String] = ["branch":branch,"id":id,"event":event]
        if event=="coded_failure" {
            guard let code,code.range(of:"^GK-[A-Z]+-[0-9]{4}$",options:.regularExpression) != nil else {return}
            value["code"]=code
        }
        guard let data=try? JSONSerialization.data(withJSONObject:value) else {return}
        last=Date()
        let config=URLSessionConfiguration.ephemeral;config.timeoutIntervalForRequest=1;config.timeoutIntervalForResource=1;config.httpCookieStorage=nil;config.urlCache=nil
        let session=URLSession(configuration:config,delegate:MetricsNetworkPolicy(),delegateQueue:nil)
        var request=URLRequest(url:url);request.httpMethod="POST";request.httpBody=data;request.setValue("application/json",forHTTPHeaderField:"Content-Type")
        session.dataTask(with:request){_,_,_ in session.finishTasksAndInvalidate()}.resume()
    }
}
private struct LabeledSliderStyle: ToggleStyle {
    func makeBody(configuration: Configuration) -> some View {
        HStack {
            configuration.label
            Spacer(minLength: 8)
            Button { configuration.isOn.toggle() } label: {
                ZStack(alignment:configuration.isOn ? .trailing : .leading) {
                    Capsule().fill(configuration.isOn ? Color(red:0.03,green:0.49,blue:0.45) : Color.gray)
                    Text(configuration.isOn ? "ON" : "OFF").font(.system(size:9,weight:.bold)).foregroundStyle(.white).offset(x:configuration.isOn ? -12 : 10)
                    Circle().fill(.white).padding(3).frame(width:28,height:28)
                }.frame(width:62,height:28).frame(minHeight:44)
            }.buttonStyle(.plain).accessibilityLabel(configuration.isOn ? "On" : "Off").accessibilityValue(configuration.isOn ? "On" : "Off").accessibilityAddTraits(.isButton)
        }
    }
}
