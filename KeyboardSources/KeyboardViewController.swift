import UIKit

final class KeyboardViewController: UIInputViewController {
    private let teal = UIColor(red: 26 / 255, green: 158 / 255, blue: 143 / 255, alpha: 1)
    private let stack = UIStackView()
    private var shifted = false
    private var numbers = false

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
        renderKeys()
    }

    private func renderKeys() {
        stack.arrangedSubviews.forEach {
            stack.removeArrangedSubview($0)
            $0.removeFromSuperview()
        }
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
