import SwiftUI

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
                        if !notice.isEmpty { Text(notice).font(.caption).foregroundStyle(.secondary).accessibilityLabel(notice) }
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
                .onAppear { updates.check() }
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
private struct ReceiverSettings: View {
    @Environment(\.dismiss) private var dismiss
    @State private var relay: String
    @State private var token: String
    @State private var visible = false
    @State private var error = ""
    let save: (String,String) -> Void
    init(relay: String, token: String, save: @escaping (String,String) -> Void) {
        _relay = State(initialValue: relay); _token = State(initialValue: token); self.save = save
    }
    var body: some View {
        NavigationStack {
            Form {
                Section("Network relay") {
                    TextField("HTTPS relay root URL", text: $relay).keyboardType(.URL).textInputAutocapitalization(.never).autocorrectionDisabled()
                    HStack {
                        Group { if visible { TextField("Keyboard relay token", text: $token) } else { SecureField("Keyboard relay token", text: $token) } }.textInputAutocapitalization(.never).autocorrectionDisabled()
                        Button { visible.toggle() } label: { Image(systemName: visible ? "eye.slash" : "eye").frame(width: 44, height: 44) }.buttonStyle(.plain).accessibilityLabel(visible ? "Hide token" : "Show token")
                    }
                    Text("Settings stay in memory until you close this app. Copy them into GhostKeys Keyboard to enable remote typing; the clipboard copy expires after two minutes.").font(.caption).foregroundStyle(.secondary)
                }
                if !error.isEmpty { Text(error).foregroundStyle(.red).font(.caption) }
            }.navigationTitle("Settings").navigationBarTitleDisplayMode(.inline)
                .toolbar {
                    ToolbarItem(placement: .cancellationAction) { Button { dismiss() } label: { Image(systemName: "xmark").foregroundStyle(.red) }.accessibilityLabel("Cancel settings") }
                    ToolbarItem(placement: .confirmationAction) { Button("Save") {
                        guard let url = URL(string: relay), url.scheme == "https", url.host != nil, url.user == nil, url.password == nil, url.query == nil, url.fragment == nil, (url.path.isEmpty || url.path == "/"), token.count >= 32, !token.contains("\r"), !token.contains("\n") else { error = "Enter a trusted HTTPS root URL and keyboard token of at least 32 characters"; return }
                        save(relay,token); dismiss()
                    } }
                }
        }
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
                        GhostKeysMark().frame(width: 64, height: 64)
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
