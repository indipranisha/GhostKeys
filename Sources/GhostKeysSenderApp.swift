import SwiftUI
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
        WindowGroup { SenderView().environmentObject(model) }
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
                        Text(model.status).font(.caption).foregroundStyle(.secondary).frame(maxWidth: .infinity, alignment: .leading)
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
                numberField("Batch size · 2–64 characters", value: $model.batchSize, hint: "2–64")
                    .disabled(!model.batchMode || model.sending)
                Text("Saved Humanise settings apply in Batch mode. Select Character to edit them.").font(.caption).foregroundStyle(.secondary)
            } else if tab == 1 {
                VStack(spacing: 8) {
                    Toggle("Random pause interval", isOn: $model.randomPauses).font(.subheadline)
                    HStack(alignment: .top, spacing: 8) {
                        numberField("Every N characters", value: $model.pauseEvery, hint: "0 = off")
                        numberField("Min (ms)", value: $model.minPauseMs)
                        numberField("Max (ms)", value: $model.maxPauseMs)
                    }
                    HStack(alignment: .center, spacing: 10) {
                        Toggle("Introduce typing mistakes", isOn: $model.introduceMistakes).font(.subheadline)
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
        }.font(.caption).foregroundStyle(.secondary)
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
                Image(systemName: label == "Network" ? "wifi" : "shield.lefthalf.filled")
                Text("\(label): \(available ? (active ? (label == "Network" ? "Connected" : "Armed") : (label == "Network" ? "Disconnected" : "Disarmed")) : "Unavailable")")
            }.font(.caption.weight(.semibold)).frame(maxWidth: .infinity, minHeight: 44)
                .foregroundStyle(color).background(color.opacity(0.08), in: Capsule())
                .overlay(Capsule().stroke(color.opacity(0.25), lineWidth: 0.5))
        }.buttonStyle(.plain).disabled(!available && label == "Receiver").accessibilityLabel("\(label) \(active ? "on" : "off")")
    }
    private func numberField(_ title: String, value: Binding<Int>, hint: String? = nil) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(title).font(.caption2).foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true)
            TextField(title, value: value, format: .number).keyboardType(.numberPad).font(.body)
                .accessibilityLabel(title)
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

private struct SettingsView: View {
    @EnvironmentObject private var model: SenderModel
    @Environment(\.dismiss) private var dismiss
    @State private var draftProfile = ConnectionProfile()
    @State private var draftPassword = ""
    @State private var draftToken = ""
    @State private var errorMessage = ""
    @State private var showInvalid = false
    @State private var showScanner = false
    var body: some View {
        NavigationStack {
            Form {
                Section("Network connection") {
                    field("Receiver IPv4 address") { TextField("Receiver IPv4 address", text: $draftProfile.host).keyboardType(.numbersAndPunctuation) }
                    field("SSH port") { TextField("SSH port", value: $draftProfile.sshPort, format: .number).keyboardType(.numberPad) }
                    field("SSH username") { TextField("SSH username", text: $draftProfile.username) }
                    field("SSH password") { SecureField("SSH password", text: $draftPassword) }
                    field("Receiver token") { SecureField("Receiver token", text: $draftToken) }
                    field("Receiver port") { TextField("Receiver port", value: $draftProfile.receiverPort, format: .number).keyboardType(.numberPad) }
                    field("Trusted SSH host public key") { TextField("Trusted SSH host public key", text: $draftProfile.trustedHostKey, axis: .vertical).lineLimit(2...4) }
                }
                Section { Text("Scan a GhostKeys receiver QR or enter the details manually. Scanning changes this draft only. Password, ports and trusted SSH key are preserved; Save applies the changes.").font(.caption) }
            }.textInputAutocapitalization(.never).autocorrectionDisabled()
            .navigationTitle("Settings").navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) { Button { dismiss() } label: { Image(systemName: "xmark.circle.fill").foregroundStyle(.red) }.accessibilityLabel("Cancel") }
                ToolbarItemGroup(placement: .confirmationAction) {
                    Button { showScanner = true } label: { Image(systemName: "qrcode.viewfinder") }.accessibilityLabel("Scan receiver QR")
                    Button("Save") { if model.applySettings(profile: draftProfile, password: draftPassword, token: draftToken) { dismiss() } else { errorMessage = model.status; showInvalid = true } }
                }
            }
            .onAppear { draftProfile = model.profile; draftPassword = model.password; draftToken = model.token }
            .sheet(isPresented: $showScanner) {
                ReceiverQRScanner { raw in
                    showScanner = false
                    do { let pairing = try ReceiverPairing.parse(raw); draftProfile.host = pairing.ip; draftProfile.username = pairing.username; draftToken = pairing.token }
                    catch { errorMessage = error.localizedDescription; showInvalid = true }
                }
            }
            .alert("Check settings", isPresented: $showInvalid) { Button("OK", role: .cancel) { } } message: { Text(errorMessage) }
        }.tint(brand)
    }
    private func field<Content: View>(_ title: String, @ViewBuilder content: () -> Content) -> some View {
        VStack(alignment: .leading, spacing: 6) { Text(title).font(.caption).foregroundStyle(.secondary); content().accessibilityLabel(title) }.padding(.vertical, 3)
    }
}

struct ReceiverPairing: Decodable {
    let type: String; let version: Int; let ip: String; let username: String; let token: String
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
