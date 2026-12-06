import SwiftUI

@main
struct GhostKeysSenderApp: App {
    @StateObject private var model = SenderModel()
    var body: some Scene {
        WindowGroup { SenderView().environmentObject(model) }
    }
}

private let brand = Color(red: 26/255, green: 158/255, blue: 143/255)
private let canvas = Color(red: 240/255, green: 244/255, blue: 243/255)

struct SenderView: View {
    @EnvironmentObject private var model: SenderModel
    @State private var showSettings = false
    @State private var showAbout = false
    @State private var tab = 0
    var body: some View {
        ScrollView {
            VStack(spacing: 10) {
                HStack(spacing: 10) {
                    Image(uiImage: UIImage(contentsOfFile: Bundle.main.path(forResource: "ghostkeys-logo", ofType: "png") ?? "") ?? UIImage())
                        .resizable().scaledToFit().frame(width: 52, height: 52)
                    VStack(alignment: .leading) {
                        Text("GhostKeys").font(.title2.bold())
                        Text("Sender | v2.3.0").font(.caption).foregroundStyle(.secondary)
                    }
                    Spacer()
                    Button { showSettings = true } label: { Image(systemName: "gearshape.fill") }
                        .accessibilityLabel("Settings")
                    Button { showAbout = true } label: { Image(systemName: "info.circle.fill") }
                        .accessibilityLabel("About")
                }.foregroundStyle(brand)
                .padding(.horizontal, 2)

                card {
                    HStack(spacing: 8) {
                        stateControl(label: "Network", active: model.connected, available: true,
                                     action: { model.connected ? model.disconnect() : model.connect() })
                        stateControl(label: "Receiver", active: model.armed, available: model.connected,
                                     action: { model.setArmed(!model.armed) })
                    }
                    Text(model.status).font(.caption).foregroundStyle(.secondary).frame(maxWidth: .infinity, alignment: .leading)
                }
                card {
                    HStack { Text("Text to send").font(.headline); Spacer(); Text("\(wordCount) words · \(model.text.count) chars").font(.caption).foregroundStyle(.secondary) }
                    TextEditor(text: $model.text).frame(minHeight: 150).scrollContentBackground(.hidden)
                        .padding(6).background(Color.white, in: RoundedRectangle(cornerRadius: 8))
                        .overlay(RoundedRectangle(cornerRadius: 8).stroke(Color.gray.opacity(0.2)))
                        .accessibilityLabel("Text to send")
                    if model.sending { Text("Sent \(model.sentCharacters) of \(model.text.count) characters").font(.caption).foregroundStyle(brand) }
                    HStack {
                        if model.sending {
                            Button(model.paused ? "Resume" : "Pause") { model.pauseOrResume() }
                            Button("Stop") { model.stop() }.tint(.red)
                        } else {
                            Button("Send") { model.send() }.disabled(!model.connected || !model.armed || model.text.isEmpty)
                        }
                    }.buttonStyle(.borderedProminent).tint(brand).frame(maxWidth: .infinity, alignment: .leading)
                }
                card {
                    Text("Typing preferences").font(.headline).frame(maxWidth: .infinity, alignment: .leading)
                    HStack(spacing: 10) {
                        numberField("Words per minute", value: $model.wpm)
                        numberField("Start countdown (ms)", value: $model.countdownMs)
                    }
                    Picker("Typing options", selection: $tab) {
                        Text("Timing").tag(0)
                        Text("Humanise").tag(1)
                        Text("Batch").tag(2)
                    }.pickerStyle(.segmented)
                    if tab == 2 {
                        Picker("Typing mode",selection:$model.batchMode) {Text("Character").tag(false);Text("Batch").tag(true)}.pickerStyle(.segmented).disabled(model.sending)
                        numberField("Batch size · 2–64 characters",value:$model.batchSize).disabled(!model.batchMode || model.sending)
                        Text("Saved Humanise values run on the receiver. Switch to Character to edit them.").font(.caption).foregroundStyle(.secondary)
                    } else if tab == 1 {
                        VStack {
                            Toggle("Random pause interval",isOn:$model.randomPauses)
                            HStack {numberField("Every N characters",value:$model.pauseEvery);numberField("Min (ms)",value:$model.minPauseMs);numberField("Max (ms)",value:$model.maxPauseMs)}
                            Toggle("Introduce typing mistakes",isOn:$model.introduceMistakes)
                            numberField("Rate (%)",value:$model.mistakeRate)
                        }.disabled(model.batchMode || model.sending)
                    } else { Text("Speed and countdown apply to both typing modes.").font(.caption).foregroundStyle(.secondary) }

                }
            }.padding(16)
        }.background(canvas)
            .sheet(isPresented: $showSettings) { SettingsView().environmentObject(model) }
            .sheet(isPresented: $showAbout) { AboutView() }
    }
    private var wordCount: Int { model.text.split(whereSeparator: \.isWhitespace).count }
    private func card<Content: View>(@ViewBuilder content: () -> Content) -> some View {
        VStack(alignment: .leading, spacing: 10, content: content).padding(14)
            .frame(maxWidth: .infinity)
            .background(Color.white, in: RoundedRectangle(cornerRadius: 14))
            .overlay(RoundedRectangle(cornerRadius: 14).stroke(Color.gray.opacity(0.2), lineWidth: 0.5))
    }
    private func stateControl(label: String, active: Bool, available: Bool, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            HStack(spacing: 6) {
                Circle().fill(available ? (active ? .green : .red) : .gray).frame(width: 8, height: 8)
                Text("\(label): \(available ? (active ? (label == "Network" ? "Connected" : "Armed") : (label == "Network" ? "Disconnected" : "Disarmed")) : "Unavailable")")
                    .font(.caption).lineLimit(1).minimumScaleFactor(0.7)
            }.frame(maxWidth: .infinity).padding(.vertical, 9)
                .background((available ? (active ? Color.green : Color.red) : Color.gray).opacity(0.08), in: Capsule())
        }.buttonStyle(.plain).disabled(!available && label == "Receiver")
            .accessibilityLabel("\(label) \(active ? "on" : "off")")
    }
    private func numberField(_ title: String, value: Binding<Int>) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(title).font(.caption2).foregroundStyle(.secondary)
            TextField(title, value: value, format: .number).keyboardType(.numberPad).font(.subheadline)
                .padding(8).background(Color.white, in: RoundedRectangle(cornerRadius: 8))
                .overlay(RoundedRectangle(cornerRadius: 8).stroke(Color.gray.opacity(0.35), lineWidth: 0.5))
        }.frame(maxWidth: .infinity)
    }
}

private struct SettingsView: View {
    @EnvironmentObject private var model: SenderModel
    @Environment(\.dismiss) private var dismiss
    @State private var draftProfile = ConnectionProfile()
    @State private var draftPassword = ""
    @State private var draftToken = ""
    @State private var showInvalid = false
    var body: some View {
        NavigationStack {
            Form {
                Section("Network connection") {
                    TextField("Receiver IPv4 address", text: $draftProfile.host).textInputAutocapitalization(.never).keyboardType(.numbersAndPunctuation)
                    TextField("SSH port", value: $draftProfile.sshPort, format: .number).keyboardType(.numberPad)
                    TextField("SSH username", text: $draftProfile.username).textInputAutocapitalization(.never)
                    SecureField("SSH password", text: $draftPassword)
                    SecureField("Receiver token", text: $draftToken)
                    TextField("Receiver port", value: $draftProfile.receiverPort, format: .number).keyboardType(.numberPad)
                    TextField("Trusted SSH host public key", text: $draftProfile.trustedHostKey, axis: .vertical)
                        .textInputAutocapitalization(.never).lineLimit(2...4)
                }
                Section { Text("Verify the receiver SSH host key through a trusted channel before pasting it here. Password and token are stored in this device's Keychain.").font(.caption) }
            }
            .navigationTitle("Settings")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) { Button("Cancel") { dismiss() } }
                ToolbarItem(placement: .confirmationAction) { Button("Save") {
                    if model.applySettings(profile: draftProfile, password: draftPassword, token: draftToken) { dismiss() } else { showInvalid = true }
                } }
            }
            .onAppear {
                draftProfile = model.profile
                draftPassword = model.password
                draftToken = model.token
            }
            .alert("Check settings", isPresented: $showInvalid) {
                Button("OK", role: .cancel) { }
            } message: { Text(model.status) }
        }
    }
}

private struct AboutView: View {
    @Environment(\.dismiss) private var dismiss
    var body: some View {
        NavigationStack {
            VStack(spacing: 16) {
                Image(uiImage: UIImage(contentsOfFile: Bundle.main.path(forResource: "ghostkeys-logo", ofType: "png") ?? "") ?? UIImage())
                    .resizable().scaledToFit().frame(width: 120, height: 120)
                Text("GhostKeys").font(.title.bold())
                Text("Sent text remotely. Effortlessly!")
                Text("Version 2.3.0 development candidate").font(.caption).foregroundStyle(.secondary)
                Link("Open repository", destination: URL(string: "https://github.com/indipranisha/GhostKeys")!)
                Link("Check updates", destination: URL(string: "https://github.com/indipranisha/GhostKeys/releases")!)
                HStack { Text("Created with ❤️ by"); Link("Prateek Dubey", destination: URL(string: "http://prateekdubey.in")!) }
                Link("Developer on LinkedIn", destination: URL(string: "https://www.linkedin.com/in/progressiveprateek/")!)
                Spacer()
            }.padding(24).frame(maxWidth: .infinity).background(canvas)
                .navigationTitle("About")
                .toolbar { ToolbarItem(placement: .topBarTrailing) { Button { dismiss() } label: { Image(systemName: "xmark.circle.fill").foregroundStyle(.red) }.accessibilityLabel("Close") } }
        }
    }
}
