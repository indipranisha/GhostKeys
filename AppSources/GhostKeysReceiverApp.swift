import SwiftUI

@main
struct GhostKeysReceiverApp: App {
    var body: some Scene {
        WindowGroup {
            ReceiverHome()
        }
    }
}

private struct ReceiverHome: View {
    @State private var sample = ""
    @State private var relay = ""
    @State private var token = ""
    @State private var notice = ""
    @State private var probe = RelayProbe()

    private let teal = Color(red: 26 / 255, green: 158 / 255, blue: 143 / 255)

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 14) {
                    HStack(spacing: 14) {
                        Image("GhostKeysLogo")
                            .resizable()
                            .scaledToFit()
                            .frame(width: 64, height: 64)
                            .accessibilityHidden(true)
                        VStack(alignment: .leading, spacing: 3) {
                            Text("GhostKeys").font(.title2.bold())
                            Text("Receiver | v2.1.2").foregroundStyle(.secondary)
                        }
                    }
                    .padding(.bottom, 4)

                    card {
                        Label("Keyboard preview", systemImage: "keyboard")
                            .font(.headline)
                        Text("Add GhostKeys Keyboard in Settings → General → Keyboard → Keyboards. Then select it with the globe key in the field below.")
                            .font(.subheadline)
                            .foregroundStyle(.secondary)
                        TextEditor(text: $sample)
                            .frame(minHeight: 110)
                            .padding(6)
                            .background(Color(uiColor: .secondarySystemBackground))
                            .clipShape(RoundedRectangle(cornerRadius: 8))
                            .accessibilityLabel("Keyboard preview text")
                    }

                    card {
                        Label("HTTPS relay settings", systemImage: "network").font(.headline)
                        TextField("https://relay.example:8766", text: $relay).keyboardType(.URL).textInputAutocapitalization(.never).autocorrectionDisabled()
                        SecureField("Keyboard relay token", text: $token)
                        Text("Use a trusted HTTPS certificate. The relay runs on your Mac/Linux SSH host. Enable Full Access for GhostKeys Keyboard, select it in the target field, then tap Paste relay and Remote. Settings stay in keyboard memory only. Typed document content is never read or uploaded.").font(.caption)
                        Button("Check relay access") {
                            notice = "Checking relay…"
                            probe.check(relay, token: token) { notice = $0 }
                        }
                        Button("Copy relay settings") {
                            guard let url = URL(string: relay), url.scheme == "https", url.host != nil, token.count >= 32,
                                  let data = try? JSONSerialization.data(withJSONObject: ["relay_url":relay,"token":token]),
                                  let text = String(data:data, encoding:.utf8) else { notice = "Enter HTTPS URL and a token of at least 32 characters"; return }
                            UIPasteboard.general.setItems([["public.utf8-plain-text":text]], options: [.localOnly:true,.expirationDate:Date().addingTimeInterval(120)])
                            notice = "Copied privately for 2 minutes. Paste only into GhostKeys Keyboard."
                        }
                        Text(notice).font(.caption)

                    }
                    HStack { Text("Created with ❤️ by"); Link("Prateek Dubey", destination: URL(string: "http://prateekdubey.in")!) }
                    Text("GhostKeys - Sent text remotely. Effortlessly!")
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                        .frame(maxWidth: .infinity)
                }
                .padding(16)
            }
            .background(Color(red: 240 / 255, green: 244 / 255, blue: 243 / 255))
            .toolbar(.hidden, for: .navigationBar)
        }
        .tint(teal)
    }

    private func card<Content: View>(@ViewBuilder content: () -> Content) -> some View {
        VStack(alignment: .leading, spacing: 10, content: content)
            .padding(14)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(Color(uiColor: .systemBackground))
            .clipShape(RoundedRectangle(cornerRadius: 14))
            .overlay(RoundedRectangle(cornerRadius: 14).stroke(Color(uiColor: .separator).opacity(0.35)))
    }
}
