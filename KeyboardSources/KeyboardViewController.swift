import UIKit

final class KeyboardViewController: UIInputViewController {
    private let teal = UIColor(red: 26 / 255, green: 158 / 255, blue: 143 / 255, alpha: 1)
    private let stack = UIStackView()
    private var shifted = false
    private var numbers = false
    private let remote = RelayClient()
    // Keep arming for the extension process lifetime, including controller recreation.
    private static let sharedReceiver = ReceiverProtocol()
    private let receiver = KeyboardViewController.sharedReceiver
    private let relayStatus = UILabel()
    private var relayURL: URL?
    private var relayToken = ""
    private var remoteEnabled = false
    private var relayConnected = false
    private var networkButton: UIButton?
    private var armButton: UIButton?
    private var document: UUID?

    override func viewWillDisappear(_ animated: Bool) {
        remote.stop(); receiver.stop(); remoteEnabled = false; relayConnected = false
        super.viewWillDisappear(animated)
    }
    override func textWillChange(_ textInput: UITextInput?) { receiver.session = nil }
    @objc private func pasteRelay() {
        guard hasFullAccess else { relayStatus.text = "Enable Full Access in iOS Keyboard settings"; return }
        guard let text = UIPasteboard.general.string, let data = text.data(using: .utf8),
              let value = try? JSONSerialization.jsonObject(with: data) as? [String: String],
              let raw = value["relay_url"], let url = URL(string: raw), url.scheme == "https",
              let token = value["token"], token.count >= 32 else { relayStatus.text = "Copy relay settings in GhostKeys Receiver first"; return }
        remote.stop(); receiver.stop(); remoteEnabled = false
        relayConnected = false; renderStatus()
        relayURL = url; relayToken = token
        relayStatus.text = "Relay configured. Tap Remote to enable."
    }
    private func renderStatus() {
        let ready = remoteEnabled && relayConnected
        networkButton?.setTitle(remoteEnabled ? (ready ? "Network: Connected" : "Connecting…") : "Network: Disconnected", for: .normal)
        networkButton?.backgroundColor = ready ? UIColor.systemGreen.withAlphaComponent(0.12) : UIColor.systemRed.withAlphaComponent(0.08)
        networkButton?.setTitleColor(ready ? .systemGreen : .systemRed, for: .normal)
        networkButton?.setImage(circuitImage(connected: ready), for: .normal)
        networkButton?.tintColor = ready ? .systemGreen : .systemRed
        armButton?.setTitle(ready ? (receiver.armed ? "Receiver: Armed" : "Receiver: Disarmed") : "Receiver: Unavailable", for: .normal)
        armButton?.setTitleColor(ready ? (receiver.armed ? .systemGreen : .systemRed) : .secondaryLabel, for: .normal)
        armButton?.backgroundColor = ready ? (receiver.armed ? UIColor.systemGreen : UIColor.systemRed).withAlphaComponent(0.08) : UIColor.secondarySystemFill
        armButton?.isEnabled = ready
    }
    private func circuitImage(connected: Bool) -> UIImage {
        UIGraphicsImageRenderer(size: CGSize(width: 24, height: 24)).image { renderer in
            let context = renderer.cgContext
            context.setStrokeColor(UIColor.label.cgColor); context.setLineWidth(1.7); context.setLineCap(.round)
            context.move(to: CGPoint(x: 2,y: 12)); context.addLine(to: CGPoint(x: 6,y: 12))
            context.move(to: CGPoint(x: 18,y: 12)); context.addLine(to: CGPoint(x: 22,y: 12))
            context.move(to: CGPoint(x: 8,y: 12)); context.addLine(to: CGPoint(x: 16,y: connected ? 12 : 7))
            context.strokePath()
            context.strokeEllipse(in: CGRect(x: 6,y: 10,width: 4,height: 4))
            context.strokeEllipse(in: CGRect(x: 14,y: 10,width: 4,height: 4))
        }.withRenderingMode(.alwaysTemplate)
    }
    @objc private func toggleArmed() {
        guard remoteEnabled && relayConnected else { return }
        receiver.setArmed(!receiver.armed); renderStatus()
    }
    @objc private func toggleRemote() {
        if remoteEnabled { remote.stop(); receiver.stop(); remoteEnabled = false; relayConnected = false; renderStatus(); relayStatus.text = "Remote input disabled"; return }
        guard hasFullAccess, let relayURL else { relayStatus.text = "Enable Full Access, then paste relay settings"; return }
        remoteEnabled = true; relayConnected = false; renderStatus()
        remote.start(url: relayURL, token: relayToken)
    }

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = UIColor(red: 240 / 255, green: 244 / 255, blue: 243 / 255, alpha: 1)
        stack.axis = .vertical
        stack.spacing = 6
        stack.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(stack)
        NSLayoutConstraint.activate([
            stack.leadingAnchor.constraint(equalTo: view.leadingAnchor, constant: 6),
            stack.trailingAnchor.constraint(equalTo: view.trailingAnchor, constant: -6),
            stack.topAnchor.constraint(equalTo: view.topAnchor, constant: 8),
            stack.bottomAnchor.constraint(equalTo: view.bottomAnchor, constant: -8)
        ])
        receiver.insert = { [weak self] text in self?.textDocumentProxy.insertText(text) }
        receiver.delete = { [weak self] in self?.textDocumentProxy.deleteBackward() }
        receiver.focusValid = { [weak self] in guard let self else { return false };return self.document == self.textDocumentProxy.documentIdentifier }
        receiver.available = { [weak self] in guard let self else { return false }; return self.remoteEnabled && self.hasFullAccess && self.view.window != nil }
        remote.handle = { [weak self] path, data in
            guard let self else { throw NSError(domain: "GhostKeys", code: 1) }
            if path == "/begin" { self.document = self.textDocumentProxy.documentIdentifier }
            if path == "/key" || path == "/corrected_key" {
                guard self.document == self.textDocumentProxy.documentIdentifier else { self.receiver.stop(); throw NSError(domain: "GhostKeys", code: 2, userInfo: [NSLocalizedDescriptionKey:"Target field changed; restart the send"]) }
            }
            let result = try self.receiver.process(path, data)
            self.renderStatus()
            return result
        }
        remote.status = { [weak self] message in
            self?.relayStatus.text = message
            self?.relayConnected = message.hasPrefix("Relay connected")
            if !message.hasPrefix("Relay connected") { self?.receiver.stop(); self?.remoteEnabled = false }
            self?.renderStatus()
        }
        renderKeys()
    }

    private func renderKeys() {
        stack.arrangedSubviews.forEach {
            stack.removeArrangedSubview($0)
            $0.removeFromSuperview()
        }
        let controls = UIStackView(); controls.axis = .horizontal; controls.distribution = .fillEqually
        let paste = key("Paste relay", id: "pasteRelay", label: "Paste relay settings")
        paste.addTarget(self, action: #selector(pasteRelay), for: .touchUpInside)
        let toggle = key("Remote", id: "remote", label: "Enable or disable remote input")
        toggle.addTarget(self, action: #selector(toggleRemote), for: .touchUpInside)
        networkButton = toggle; toggle.layer.cornerRadius = 20
        let arm = key("Receiver: Unavailable", id: "arming", label: "Arm or disarm receiver")
        arm.addTarget(self, action: #selector(toggleArmed), for: .touchUpInside)
        armButton = arm; arm.layer.cornerRadius = 20
        controls.addArrangedSubview(toggle); controls.addArrangedSubview(arm); stack.addArrangedSubview(controls)
        stack.addArrangedSubview(paste)
        renderStatus()
        relayStatus.text = remoteEnabled ? "Relay connected" : "Remote input disabled"
        relayStatus.font = .systemFont(ofSize: 11); relayStatus.numberOfLines = 2
        stack.addArrangedSubview(relayStatus)
        let rows = numbers
            ? ["1234567890", "@#$%&-+()/", ".,?!'\""]
            : ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
        for (rowIndex, letters) in rows.enumerated() {
            let row = UIStackView()
            row.axis = .horizontal
            row.distribution = .fillEqually
            row.spacing = 4
            if rowIndex == 2 && !numbers {
                row.addArrangedSubview(key("⇧", id: "shift", label: "Shift"))
            }
            for letter in letters {
                let caption = shifted ? String(letter).uppercased() : String(letter)
                row.addArrangedSubview(key(caption, id: String(letter), label: caption))
            }
            if rowIndex == 2 {
                row.addArrangedSubview(key("⌫", id: "delete", label: "Delete"))
            }
            stack.addArrangedSubview(row)
        }
        let bottom = UIStackView()
        bottom.axis = .horizontal
        bottom.spacing = 4
        bottom.addArrangedSubview(key(numbers ? "ABC" : "123", id: "mode", label: numbers ? "Letters" : "Numbers"))
        let next = key("🌐", id: "next", label: "Next keyboard")
        next.addTarget(self, action: #selector(nextKeyboard(_:forEvent:)), for: .allTouchEvents)
        bottom.addArrangedSubview(next)
        bottom.addArrangedSubview(key("space", id: "space", label: "Space"))
        bottom.addArrangedSubview(key("return", id: "return", label: "Return"))
        bottom.distribution = .fillProportionally
        stack.addArrangedSubview(bottom)
        for row in stack.arrangedSubviews {
            row.heightAnchor.constraint(greaterThanOrEqualToConstant: 48).isActive = true
        }
    }

    private func key(_ title: String, id: String, label: String) -> UIButton {
        let button = UIButton(type: .system)
        button.setTitle(title, for: .normal)
        button.titleLabel?.font = .systemFont(ofSize: 17, weight: .medium)
        button.titleLabel?.adjustsFontSizeToFitWidth = true
        button.backgroundColor = id == "return" ? teal : .white
        button.setTitleColor(id == "return" ? .white : .label, for: .normal)
        button.layer.cornerRadius = 6
        button.accessibilityIdentifier = id
        button.accessibilityLabel = label
        button.addTarget(self, action: #selector(keyPressed(_:)), for: .touchUpInside)
        return button
    }

    @objc private func keyPressed(_ sender: UIButton) {
        guard let id = sender.accessibilityIdentifier else { return }
        if id == "pasteRelay" || id == "remote" || id == "arming" { return }
        receiver.session = nil
        switch id {
        case "shift":
            shifted.toggle()
            renderKeys()
        case "mode":
            numbers.toggle()
            shifted = false
            renderKeys()
        case "delete":
            textDocumentProxy.deleteBackward()
        case "space":
            textDocumentProxy.insertText(" ")
        case "return":
            textDocumentProxy.insertText("\n")
        case "next":
            break
        default:
            textDocumentProxy.insertText(shifted ? id.uppercased() : id)
            if shifted {
                shifted = false
                renderKeys()
            }
        }
    }

    @objc private func nextKeyboard(_ sender: UIButton, forEvent event: UIEvent) {
        handleInputModeList(from: sender, with: event)
    }
}
