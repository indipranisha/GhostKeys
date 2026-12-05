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
                            Text("Receiver | v2.1.1").foregroundStyle(.secondary)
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
                        Label("Network receiver pending", systemImage: "network.slash")
                            .font(.headline)
                        Text("This candidate verifies the iOS custom keyboard and local text insertion. Remote SSH delivery is unavailable until a supported transport and device test are completed.")
                            .font(.subheadline)
                            .foregroundStyle(.secondary)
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
