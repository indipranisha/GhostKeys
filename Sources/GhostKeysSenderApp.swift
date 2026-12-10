import SwiftUI
import Security
import UIKit
import NaturalLanguage
import VisionKit
import Vision
import AVFoundation
import Darwin

@main
struct GhostKeysSenderApp: App {
    @StateObject private var model = SenderModel()
    var body: some Scene {
        WindowGroup { SenderView().environmentObject(model).onAppear { UsageMetrics.event("app_open",branch:"sender-ios") } }
    }
}

private let brand = Color(red: 26/255, green: 158/255, blue: 143/255)
private let canvas = Color(uiColor: UIColor { traits in
    traits.userInterfaceStyle == .dark ? .systemGroupedBackground : UIColor(red: 240/255, green: 244/255, blue: 243/255, alpha: 1)
})
private let panel = Color(uiColor: .secondarySystemGroupedBackground)

/// UIKit owns selection, clipboard commands and undo history; SwiftUI owns the document.
final class SenderEditorState: ObservableObject {
    weak var view: UITextView?
    @Published var revision = 0
    var editingAllowed = true
    var changed: (() -> Void)?
    var hasSelection: Bool { (view?.selectedRange.length ?? 0) > 0 }
    var hasText: Bool { !(view?.text.isEmpty ?? true) }
    var canUndo: Bool { view?.undoManager?.canUndo == true }
    var canRedo: Bool { view?.undoManager?.canRedo == true }
    func perform(_ action: String) {
        guard let view else { return }
        guard editingAllowed || action == "Copy" || action == "Select all" else { return }
        switch action {
        case "Copy":
            if hasSelection { view.copy(nil) }
            else if hasText { UIPasteboard.general.string = view.text }
        case "Select all": view.becomeFirstResponder(); view.selectAll(nil)
        case "Cut": guard hasSelection else { return }; view.becomeFirstResponder(); view.cut(nil)
        case "Paste": view.becomeFirstResponder(); view.paste(nil)
        case "Undo": view.becomeFirstResponder(); view.undoManager?.undo()
        case "Redo": view.becomeFirstResponder(); view.undoManager?.redo()
        case "Clear":
            guard hasText else { return }
            view.becomeFirstResponder()
            view.selectedRange = NSRange(location: 0, length: (view.text as NSString).length)
            view.insertText("")
        default: return
        }
        changed?(); revision += 1
    }
}

private struct SenderTextEditor: UIViewRepresentable {
    @Binding var text: String
    @ObservedObject var state: SenderEditorState
    var sending: Bool
    var acknowledged: Int
    func makeCoordinator() -> Coordinator { Coordinator(self) }
    func makeUIView(context: Context) -> UITextView {
        let view = UITextView()
        let accessory = UIToolbar()
        accessory.sizeToFit()
        accessory.items = [
            UIBarButtonItem(barButtonSystemItem: .flexibleSpace, target: nil, action: nil),
            UIBarButtonItem(barButtonSystemItem: .done, target: view, action: #selector(UIResponder.resignFirstResponder))
        ]
        view.inputAccessoryView = accessory
        view.font = .preferredFont(forTextStyle: .body)
        view.adjustsFontForContentSizeCategory = true
        view.backgroundColor = .clear
        view.textContainerInset = UIEdgeInsets(top: 12, left: 8, bottom: 12, right: 8)
        view.accessibilityLabel = "Text to send"
        view.delegate = context.coordinator
        view.keyboardDismissMode = .interactive
        state.view = view
        state.changed = { [weak coordinator = context.coordinator] in coordinator?.sync() }
        return view
    }
    func updateUIView(_ view: UITextView, context: Context) {
        context.coordinator.parent = self
        context.coordinator.updating = true
        defer { context.coordinator.updating = false }
        state.editingAllowed = !sending
        if view.text != text { view.text = text }
        view.isEditable = !sending
        view.isSelectable = true
        let storage = view.textStorage
        let range = NSRange(location: 0, length: storage.length)
        view.undoManager?.disableUndoRegistration()
        storage.removeAttribute(.backgroundColor, range: range)
        let count = (String(text.prefix(max(0, acknowledged))) as NSString).length
        if sending && count > 0 {
            storage.addAttribute(.backgroundColor, value: UIColor.systemTeal.withAlphaComponent(0.15), range: NSRange(location: 0, length: min(count, storage.length)))
            view.scrollRangeToVisible(NSRange(location: min(count, storage.length), length: 0))
        }
        view.undoManager?.enableUndoRegistration()
    }
    static func dismantleUIView(_ view: UITextView, coordinator: Coordinator) {
        coordinator.parent.state.changed = nil
        coordinator.parent.state.view = nil
    }
    final class Coordinator: NSObject, UITextViewDelegate {
        var parent: SenderTextEditor
        var updating = false
        init(_ parent: SenderTextEditor) { self.parent = parent }
        func sync() {
            guard let view = parent.state.view else { return }
            if parent.text != view.text { parent.text = view.text }
        }
        func textViewDidChange(_ textView: UITextView) { sync(); parent.state.revision += 1 }
        func textViewDidChangeSelection(_ textView: UITextView) { if !updating { parent.state.revision += 1 } }
    }
}

struct SenderView: View {
    @StateObject private var updates = GhostKeysUpdateState()
    @EnvironmentObject private var model: SenderModel
    @StateObject private var editor = SenderEditorState()
    @State private var showSettings = false
    @State private var showAbout = false
    @State private var showEndSession = false
    @State private var tab = 0
    @State private var counts = TextCounts("")
    @State private var transferStarted: Date?
    @State private var transferElapsed: TimeInterval = 0
    @State private var transferredText = ""
    @State private var transferSource = ""
    var body: some View {
        ScrollView {
            VStack(spacing: 10) {
                header
                card {
                    sectionTitle("Connection", icon: "network")
                    HStack(spacing: 8) {
                        stateControl(label: "Network", active: model.connected, available: true,
                                     action: { model.connected ? model.disconnect() : model.connect() })
                        stateControl(label: "Receiver", active: model.armed, available: model.connected,
                                     action: { model.setArmed(!model.armed) })
                    }
                    if !["Connected", "Disconnected"].contains(model.status) {
                        HStack(alignment: .top) {
                            Text(model.status).textSelection(.enabled)
                            Spacer(minLength: 4)
                            Button { UIPasteboard.general.string = model.status } label: { Image(systemName: "doc.on.doc").frame(width: 44, height: 44) }.accessibilityLabel("Copy complete status or error")
                        }.font(.caption).foregroundStyle(.secondary).frame(maxWidth: .infinity, alignment: .leading)
                            .accessibilityIdentifier("sender-status")
                    }
                }
                card {
                    sectionTitle("Text to send", icon: "text.alignleft")
                    VStack(spacing: 0) {
                        editingToolbar
                        Divider()
                        SenderTextEditor(text: $model.text, state: editor, sending: model.sending, acknowledged: model.sentCharacters)
                            .frame(height: 180)
                        Text("\(counts.words) words · \(counts.characters) characters · \(counts.spaces) spaces · \(counts.sentences) sentences")
                            .font(.caption2).foregroundStyle(.secondary)
                            .frame(maxWidth: .infinity, alignment: .trailing).padding(.horizontal, 10).padding(.bottom, 8)
                            .accessibilityIdentifier("text-counts")
                    }
                    .background(panel)
                    .clipShape(RoundedRectangle(cornerRadius: 8))
                    .overlay(RoundedRectangle(cornerRadius: 8).stroke(Color(uiColor: .separator).opacity(0.35), lineWidth: 0.5))
                    if model.sending {
                        ProgressView(value: Double(min(model.sentCharacters, model.text.count)), total: Double(max(1, model.text.count)))
                            .tint(brand).accessibilityLabel("Typing progress")
                        Text("Sent \(model.text.prefix(model.sentCharacters).unicodeScalars.count) of \(counts.characters) characters").font(.caption).foregroundStyle(brand)
                    }
                    HStack(spacing: 8) {
                        Button { editor.view?.resignFirstResponder(); model.paused ? model.pauseOrResume() : model.send() } label: { Label("Start / Resume", systemImage: "play.fill") }
                            .disabled(!model.connected || !model.armed || model.text.isEmpty || (model.sending && !model.paused)).accessibilityLabel("Send")
                        Button { model.pauseOrResume() } label: { Label("Pause", systemImage: "pause.fill") }.disabled(!model.sending || model.paused)
                        Button { model.stop() } label: { Label("Stop", systemImage: "stop.fill") }.tint(.red).disabled(!model.sending)
                    }.font(.caption).buttonStyle(.borderedProminent).buttonBorderShape(.roundedRectangle(radius: 4))
                        .tint(brand).frame(maxWidth: .infinity, alignment: .leading)
                }
                preferences
                connectionDetails
            }.padding(14)
        }
        .background(canvas).tint(brand)
        .scrollDismissesKeyboard(.interactively)
        .toolbar {
            ToolbarItemGroup(placement: .keyboard) {
                Spacer()
                Button("Done") {
                    UIApplication.shared.sendAction(#selector(UIResponder.resignFirstResponder), to: nil, from: nil, for: nil)
                }.accessibilityLabel("Done")
            }
        }
        .sheet(isPresented: $showSettings) { SettingsView().environmentObject(model) }
        .sheet(isPresented: $showAbout) { AboutView().environmentObject(updates) }
        .alert("End session?", isPresented: $showEndSession) {
            Button("End session", role: .destructive) { editor.view?.resignFirstResponder(); model.disconnect() }
            Button("Cancel", role: .cancel) { }
        } message: { Text("Stop typing and disconnect from the receiver. To close GhostKeys, use the iOS app switcher.") }
        .onAppear { counts = TextCounts(model.text); updates.check() }
        .onChange(of: model.sending) { running in
            if running { transferStarted = Date(); transferElapsed = 0; transferredText = ""; transferSource = model.text }
            else if let transferStarted { transferElapsed = Date().timeIntervalSince(transferStarted) }
        }
        .onChange(of: model.text) { counts = TextCounts($0) }
        .onChange(of: model.sentCharacters) { count in if transferStarted != nil { transferredText = String(transferSource.prefix(count)) } }
    }
    private var header: some View {
        HStack(spacing: 8) {
            Image(uiImage: UIImage(contentsOfFile: Bundle.main.path(forResource: "ghostkeys-logo", ofType: "png") ?? "") ?? UIImage())
                .resizable().scaledToFit().frame(width: 52, height: 52)
                .shadow(color: .black.opacity(0.10), radius: 5, x: 0, y: 3)
                .accessibilityHidden(true)
            VStack(alignment: .leading, spacing: 2) {
                Text("GhostKeys").font(.title3.bold()).foregroundStyle(Color.primary)
                Text("Sender | v\(Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? "—")").font(.caption).foregroundStyle(.secondary)
            }
            Spacer(minLength: 0)
            headerAction("Settings", icon: "gearshape.fill", color: Color(red: 0.53, green: 0.58, blue: 0.60)) { showSettings = true }
            headerAction("About", icon: "info.circle.fill", color: Color(red: 0.47, green: 0.32, blue: 0.70)) { showAbout = true }
            headerAction("End session", icon: "power", color: .red) { showEndSession = true }
        }
    }
    private func headerAction(_ label: String, icon: String, color: Color, action: @escaping () -> Void) -> some View {
        Button { editor.view?.resignFirstResponder(); action() } label: { ZStack(alignment: .topTrailing) { Image(systemName: icon).font(.system(size: 23, weight: .medium)).frame(width: 44, height: 44); if label == "About" && updates.available != nil { Circle().fill(Color.green).frame(width: 7, height: 7) } } }
            .foregroundStyle(color).accessibilityLabel(label).help(label)
    }
    private var editingToolbar: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 0) {
                editAction("Cut", "scissors", .purple, editor.hasSelection && !model.sending)
                editAction("Copy", "doc.on.doc", brand, editor.hasText)
                editAction("Paste", "clipboard", .blue, !model.sending)
                toolbarSeparator
                editAction("Select all", "selection.pin.in.out", brand, editor.hasText)
                editAction("Undo", "arrow.uturn.backward", .orange, editor.canUndo && !model.sending)
                editAction("Redo", "arrow.uturn.forward", .orange, editor.canRedo && !model.sending)
                toolbarSeparator
                editAction("Clear", "trash", .red, editor.hasText && !model.sending)
            }
        }.background(Color(uiColor: .tertiarySystemFill))
    }
    private var toolbarSeparator: some View { Rectangle().fill(Color.secondary.opacity(0.25)).frame(width: 0.5, height: 18).padding(.horizontal, 2) }
    private func editAction(_ label: String, _ icon: String, _ color: Color, _ enabled: Bool) -> some View {
        Button { editor.perform(label) } label: { Image(systemName: icon).font(.system(size: 17, weight: .medium)).frame(width: 44, height: 44) }
            .buttonStyle(.plain).foregroundStyle(enabled ? color : Color.secondary.opacity(0.4))
            .disabled(!enabled).accessibilityLabel(label).help(label)
    }
    private var preferences: some View {
        card {
            sectionTitle("Typing preferences", icon: "slider.horizontal.3")
            HStack(spacing: 4) {
                preferenceTab("Timing", 0)
                preferenceTab("Humanise", 1)
                preferenceTab("Batch", 2)
            }.padding(3).background(Color(uiColor: .tertiarySystemFill), in: RoundedRectangle(cornerRadius: 6))
            if tab == 2 {
                Picker("Typing mode", selection: $model.batchMode) { Text("Character").tag(false); Text("Batch").tag(true) }
                    .pickerStyle(.segmented).disabled(model.sending)
                numberField("Batch size · 2–128 characters", value: $model.batchSize, hint: "2–128")
                    .disabled(!model.batchMode || model.sending)
                Text("Saved Humanise settings apply in Batch mode. Select Character to edit them.").font(.caption).foregroundStyle(.secondary)
            } else if tab == 1 {
                VStack(spacing: 8) {
                    Toggle("Random pause interval", isOn: $model.randomPauses).toggleStyle(LabeledSliderStyle()).font(.subheadline)
                    HStack(alignment: .top, spacing: 8) {
                        numberField("Every N characters", value: $model.pauseEvery, hint: "0 = off")
                        numberField("Min (ms)", value: $model.minPauseMs)
                        numberField("Max (ms)", value: $model.maxPauseMs)
                    }
                    HStack(alignment: .center, spacing: 10) {
                        Toggle("Introduce typing mistakes", isOn: $model.introduceMistakes).toggleStyle(LabeledSliderStyle()).font(.subheadline)
                        numberField("Rate (%)", value: $model.mistakeRate).frame(maxWidth: 90)
                    }
                }.disabled(model.batchMode || model.sending)
                if model.batchMode { Text("Select Character in Batch to edit Humanise settings.").font(.caption).foregroundStyle(.secondary) }
            } else {
            HStack(alignment: .top, spacing: 10) {
                numberField("Words per minute", value: $model.wpm, hint: "1–800")
                numberField("Start countdown (ms)", value: $model.countdownMs, hint: "0–30000 ms")
            }.disabled(model.sending)
                Text("Speed and countdown apply to Character and Batch typing.").font(.caption).foregroundStyle(.secondary)
            }
        }
    }
    private var connectionDetails: some View {
        card {
            sectionTitle("Connection details", icon: "network")
            Text("Sender IP: \(senderIPv4()) · Receiver IP: \(model.profile.host.isEmpty ? "—" : model.profile.host)")
            Text("SSH Port: \(model.profile.sshPort) · Receiver Port: \(model.profile.receiverPort)")
            TimelineView(.periodic(from: .now, by: 1)) { context in
                let acknowledged = transferredText
                let seconds = model.sending ? context.date.timeIntervalSince(transferStarted ?? context.date) : transferElapsed
                let divisor = max(1, seconds)
                let words = acknowledged.split(whereSeparator: \.isWhitespace).count
                Text("Transferred: \(words) words · \(acknowledged.unicodeScalars.count) characters · \(acknowledged.utf8.count) bytes")
                Text(String(format: "%.0f B/s · %.1f char/s · %.1f words/s", Double(acknowledged.utf8.count)/divisor, Double(acknowledged.unicodeScalars.count)/divisor, Double(words)/divisor))
                Text(String(format: "%.0f char/min · %.0f words/min", Double(acknowledged.unicodeScalars.count)*60/divisor, Double(words)*60/divisor))
            }
        }.font(.caption).foregroundStyle(.secondary).textSelection(.enabled)
    }
    private func preferenceTab(_ title: String, _ index: Int) -> some View {
        Button { editor.view?.resignFirstResponder(); tab = index } label: {
            Text(title).font(.subheadline.weight(.medium)).frame(maxWidth: .infinity, minHeight: 44)
                .foregroundStyle(tab == index ? Color.white : Color.secondary)
                .background(tab == index ? brand : Color.clear, in: RoundedRectangle(cornerRadius: 6))
        }.buttonStyle(.plain).accessibilityLabel(title).accessibilityAddTraits(tab == index ? .isSelected : [])
    }
    private func sectionTitle(_ title: String, icon: String) -> some View {
        Label(title, systemImage: icon).font(.subheadline.bold()).foregroundStyle(Color.primary).frame(maxWidth: .infinity, alignment: .leading)
    }
    private func card<Content: View>(@ViewBuilder content: () -> Content) -> some View {
        VStack(alignment: .leading, spacing: 10, content: content).padding(14)
            .frame(maxWidth: .infinity).background(panel, in: RoundedRectangle(cornerRadius: 14))
            .overlay(RoundedRectangle(cornerRadius: 14).stroke(Color(uiColor: .separator).opacity(0.35), lineWidth: 0.5))
    }
    private func stateControl(label: String, active: Bool, available: Bool, action: @escaping () -> Void) -> some View {
        let color: Color = available ? (active ? .green : .red) : .secondary
        return Button(action: action) {
            HStack(spacing: 6) {
                Group {
                    if label == "Network" { CircuitStateIcon(connected: active).frame(width: 20, height: 20) }
                    else { Image(systemName: "shield.lefthalf.filled") }
                }
                Text("\(label): \(available ? (active ? (label == "Network" ? "Connected" : "Armed") : (label == "Network" ? "Disconnected" : "Disarmed")) : "Unavailable")")
            }.font(.caption.weight(.semibold)).frame(maxWidth: .infinity, minHeight: 44)
                .foregroundStyle(color).background(color.opacity(0.08), in: Capsule())
                .overlay(Capsule().stroke(color.opacity(0.25), lineWidth: 0.5))
        }.buttonStyle(.plain).disabled(!available && label == "Receiver").accessibilityLabel("\(label) \(active ? "on" : "off")")
    }
    private func numberField(_ title: String, value: Binding<Int>, hint: String? = nil) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(title).font(.caption2).foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true)
            HStack(spacing: 4) {
                TextField(title, value: value, format: .number).keyboardType(.numberPad).font(.body).accessibilityLabel(title)
                VStack(spacing: 0) {
                    Button { value.wrappedValue=steppedValue(title,value.wrappedValue,1) } label: { Image(systemName:"chevron.up").font(.system(size:8,weight:.bold)).frame(width:24,height:10) }.accessibilityLabel("Increase \(title)")
                    Button { value.wrappedValue=steppedValue(title,value.wrappedValue,-1) } label: { Image(systemName:"chevron.down").font(.system(size:8,weight:.bold)).frame(width:24,height:10) }.accessibilityLabel("Decrease \(title)")
                }.buttonStyle(.plain)
            }
            if let hint { Text(hint).font(.caption2).foregroundStyle(.secondary) }
        }.padding(.horizontal, 10).padding(.vertical, 7).frame(maxWidth: .infinity, alignment: .leading)
            .background(panel, in: RoundedRectangle(cornerRadius: 8))
            .overlay(RoundedRectangle(cornerRadius: 8).stroke(Color(uiColor: .separator), lineWidth: 0.5))
    }
}

private struct TextCounts {
    let words: Int
    let spaces: Int
    let sentences: Int
    let characters: Int
    init(_ text: String) {
        words = text.split(whereSeparator: \.isWhitespace).count
        spaces = text.filter { $0 == " " }.count
        characters = text.unicodeScalars.count
        let expression = try? NSRegularExpression(pattern: "[.!?。！？]+(?=\\s|$)")
        sentences = expression?.numberOfMatches(in: text, range: NSRange(text.startIndex..., in: text)) ?? 0
    }
}

private enum SettingsSheet: String, Identifiable {
    case help, privacy, scanner
    var id: String { rawValue }
}

private struct SettingsView: View {
    @EnvironmentObject private var model: SenderModel
    @Environment(\.dismiss) private var dismiss
    @State private var draftProfile = ConnectionProfile()
    @State private var draftPassword = ""
    @State private var draftToken = ""
    @State private var errorMessage = ""
    @State private var showInvalid = false
    @State private var presentedSheet: SettingsSheet?
    @State private var draftLoaded = false
    @State private var pendingScanError: String?
    var body: some View {
        NavigationStack {
            Form {
                HelpPrivacySection(onHelp:{present(.help)},onPrivacy:{present(.privacy)})
                ProfilePicker(values: {
                    ["host":draftProfile.host,"username":draftProfile.username,"sshPort":String(draftProfile.sshPort),"receiverPort":String(draftProfile.receiverPort),"trustedHostKey":draftProfile.trustedHostKey,"password":draftPassword,"token":draftToken]
                },choose: { v in
                    draftProfile.host=v["host"] ?? "";draftProfile.username=v["username"] ?? ""
                    draftProfile.sshPort=Int(v["sshPort"] ?? "") ?? 22;draftProfile.receiverPort=Int(v["receiverPort"] ?? "") ?? 8765
                    draftProfile.trustedHostKey=v["trustedHostKey"] ?? "";draftPassword=v["password"] ?? "";draftToken=v["token"] ?? ""
                })
                Section("Network connection") {
                    field("Receiver IPv4 address") { TextField("Receiver IPv4 address", text: $draftProfile.host).keyboardType(.numbersAndPunctuation) }
                    field("SSH port") { TextField("SSH port", value: $draftProfile.sshPort, format: .number).keyboardType(.numberPad) }
                    field("SSH username") { TextField("SSH username", text: $draftProfile.username).accessibilityIdentifier("settingsSSHUsername") }
                    field("SSH password") { SecureField("SSH password", text: $draftPassword) }
                    field("Receiver token") { SecureField("Receiver token", text: $draftToken) }
                    field("Receiver port") { TextField("Receiver port", value: $draftProfile.receiverPort, format: .number).keyboardType(.numberPad) }
                    field("Trusted SSH host public key") { TextField("Trusted SSH host public key", text: $draftProfile.trustedHostKey, axis: .vertical).lineLimit(2...4) }
                    Text("Verify this public key directly on the receiver host. On macOS or Linux, read /etc/ssh/ssh_host_ed25519_key.pub. Paste the full ssh-ed25519 public-key line, not a SHA256 fingerprint or private key. Never bypass verification.").font(.caption).foregroundStyle(.secondary)
                }
                Section { Text("Scan a GhostKeys receiver QR or enter the details manually. Scanning changes this draft only. Password, ports and trusted SSH key are preserved; Save applies the changes. A first connection also needs the receiver’s verified SSH host public key below. The QR does not contain it.").font(.caption) }
            }.textInputAutocapitalization(.never).autocorrectionDisabled().scrollDismissesKeyboard(.interactively).accessibilityIdentifier("senderSettingsForm")
            .navigationTitle("Settings").navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) { Button { dismiss() } label: { Image(systemName: "xmark.circle.fill").foregroundStyle(.red) }.accessibilityLabel("Cancel") }
                ToolbarItemGroup(placement: .confirmationAction) {
                    Button { present(.scanner) } label: { Image(systemName: "qrcode.viewfinder") }.accessibilityLabel("Scan receiver QR").accessibilityIdentifier("scanReceiverQR")
                    Button("Save") { if model.applySettings(profile: draftProfile, password: draftPassword, token: draftToken) { dismiss() } else { errorMessage = model.status; showInvalid = true } }
                }
            }
            .onAppear {
                // Returning from Help, Privacy or the camera must not erase a draft.
                guard !draftLoaded else { return }
                draftLoaded=true;draftProfile=model.profile;draftPassword=model.password;draftToken=model.token
            }
        }.tint(brand)
        .sheet(item:$presentedSheet,onDismiss:showPendingScanError) { destination in
            switch destination {
            case .help: KnowledgebaseView()
            case .privacy: MetricsPrivacyView()
            case .scanner:
                ReceiverQRScanner { raw in
                    do {
                        let pairing=try ReceiverPairing.parse(raw)
                        draftProfile=pairing.applying(to:draftProfile);draftToken=pairing.token
                    } catch { pendingScanError=GKDiagnostic.describe(error.localizedDescription) }
                    presentedSheet=nil
                }
            }
        }
        .alert("Check settings",isPresented:$showInvalid) { Button("OK",role:.cancel) {} } message: {Text(errorMessage)}
    }
    private func present(_ destination:SettingsSheet) {
        guard presentedSheet==nil else { return }
        presentedSheet=destination
    }
    private func showPendingScanError() {
        guard let message=pendingScanError else { return }
        pendingScanError=nil;errorMessage=message;showInvalid=true
    }
    private func field<Content: View>(_ title: String, @ViewBuilder content: () -> Content) -> some View {
        VStack(alignment: .leading, spacing: 6) { Text(title).font(.caption).foregroundStyle(.secondary); content().accessibilityLabel(title) }.padding(.vertical, 3)
    }
}

struct ReceiverPairing: Decodable {
    let type: String; let version: Int; let ip: String; let username: String; let token: String
    /// QR v1 changes only destination, username and token; SSH trust is never imported.
    func applying(to profile:ConnectionProfile)->ConnectionProfile {
        var updated=profile;updated.host=ip;updated.username=username;return updated
    }
    static func parse(_ raw: String) throws -> ReceiverPairing {
        func invalid() -> GhostKeysError { .invalid("Scan a valid GhostKeys receiver pairing QR.") }
        guard (1...1024).contains(raw.utf8.count), let data = raw.data(using: .utf8),
              let object = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
              Set(object.keys) == Set(["type", "version", "ip", "username", "token"]),
              let value = try? JSONDecoder().decode(Self.self, from: data), value.type == "ghostkeys-ssh", value.version == 1 else { throw invalid() }
        let octets = value.ip.split(separator: ".", omittingEmptySubsequences: false)
        guard octets.count == 4, octets.allSatisfy({ !$0.isEmpty && $0.utf8.allSatisfy { (48...57).contains($0) } && Int($0).map { (0...255).contains($0) } == true }),
              (1...128).contains(value.username.count), !value.username.unicodeScalars.contains(where: { $0.value < 32 || $0.value == 127 }),
              (32...256).contains(value.token.count), value.token.utf8.allSatisfy({ (48...57).contains($0) || (65...90).contains($0) || (97...122).contains($0) || $0 == 45 || $0 == 95 }) else { throw invalid() }
        return value
    }
}

private struct ReceiverQRScanner: View {
    @Environment(\.dismiss) private var dismiss
    @State private var ready = false
    @State private var message = "Preparing camera…"
    let scanned: (String) -> Void
    var body: some View {
        NavigationStack {
            Group { if ready { QRScannerCamera(scanned: scanned, failed: { message = $0; ready = false }) } else { Text(message).padding() } }
                .navigationTitle("Scan receiver QR").navigationBarTitleDisplayMode(.inline)
                .toolbar { ToolbarItem(placement: .cancellationAction) { Button("Cancel") { dismiss() } } }
                .task {
                    guard DataScannerViewController.isSupported else { message = "QR scanning is unavailable on this device. Enter the settings manually."; return }
                    let allowed = await AVCaptureDevice.requestAccess(for: .video)
                    ready = allowed && DataScannerViewController.isAvailable
                    if !ready { message = "Allow Camera access in iOS Settings to scan, or enter the connection settings manually." }
                }
        }
    }
}
private struct QRScannerCamera: UIViewControllerRepresentable {
    let scanned: (String) -> Void
    let failed: (String) -> Void
    func makeCoordinator() -> Coordinator { Coordinator(scanned) }
    func makeUIViewController(context: Context) -> DataScannerViewController {
        let controller = DataScannerViewController(recognizedDataTypes: [.barcode(symbologies: [.qr])], qualityLevel: .balanced, recognizesMultipleItems: false, isGuidanceEnabled: true, isHighlightingEnabled: true)
        controller.delegate = context.coordinator
        return controller
    }
    func updateUIViewController(_ controller: DataScannerViewController, context: Context) {
        if !controller.isScanning {
            do { try controller.startScanning() }
            catch { DispatchQueue.main.async { failed("Camera scanning could not start. Check Camera permission or enter the settings manually.") } }
        }
    }
    static func dismantleUIViewController(_ controller: DataScannerViewController, coordinator: Coordinator) { controller.stopScanning() }
    final class Coordinator: NSObject, DataScannerViewControllerDelegate {
        let scanned: (String) -> Void; var handled = false
        init(_ scanned: @escaping (String) -> Void) { self.scanned = scanned }
        func dataScanner(_ scanner: DataScannerViewController, didAdd items: [RecognizedItem], allItems: [RecognizedItem]) {
            for item in items { if case .barcode(let barcode) = item, let payload = barcode.payloadStringValue, !handled { handled = true; scanner.stopScanning(); scanned(payload); break } }
        }
    }
}
private func senderIPv4() -> String {
    var list: UnsafeMutablePointer<ifaddrs>?
    guard getifaddrs(&list) == 0 else { return "—" }
    defer { freeifaddrs(list) }
    var pointer = list
    while let entry = pointer {
        defer { pointer = entry.pointee.ifa_next }
        guard let address = entry.pointee.ifa_addr, address.pointee.sa_family == UInt8(AF_INET), String(cString: entry.pointee.ifa_name) == "en0" else { continue }
        var buffer = [CChar](repeating: 0, count: Int(NI_MAXHOST))
        if getnameinfo(address, socklen_t(address.pointee.sa_len), &buffer, socklen_t(buffer.count), nil, 0, NI_NUMERICHOST) == 0 { return String(cString: buffer) }
    }
    return "—"
}

private struct AboutView: View {
    var body: some View { GhostKeysAboutSheet(role: "Sender") }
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

private struct CircuitStateIcon: View {
    let connected: Bool
    var body: some View {
        Canvas { context, size in
            var path = Path()
            func point(_ x: CGFloat, _ y: CGFloat) -> CGPoint { CGPoint(x: x * size.width / 24, y: y * size.height / 24) }
            path.move(to: point(2,12)); path.addLine(to: point(6,12))
            path.move(to: point(18,12)); path.addLine(to: point(22,12))
            path.move(to: point(8,12)); path.addLine(to: point(16,connected ? 12 : 7))
            path.addEllipse(in: CGRect(x: size.width * 6/24, y: size.height * 10/24, width: size.width * 4/24, height: size.height * 4/24))
            path.addEllipse(in: CGRect(x: size.width * 14/24, y: size.height * 10/24, width: size.width * 4/24, height: size.height * 4/24))
            context.stroke(path, with: .foreground, style: StrokeStyle(lineWidth: 1.7, lineCap: .round))
        }.accessibilityHidden(true)
    }
}

private func numericLimit(_ label:String)->Int {
    if label.hasPrefix("Words") { return 800 }
    if label.hasPrefix("Batch") { return 128 }
    if label.hasPrefix("Rate") { return 100 }
    if label.hasPrefix("Every") { return 10000 }
    return 30000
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

func steppedValue(_ label:String,_ value:Int,_ direction:Int)->Int {
    let low=label.hasPrefix("Words") ? 1 : label.hasPrefix("Batch") ? 2 : 0
    let high=numericLimit(label)
    let base=min(high,max(low,value))
    return min(high,max(low,base+min(1,max(-1,direction))))
}
