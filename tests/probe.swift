import Foundation
@main struct ProbeTests {
 static func main() {
    let p = RelayProbe()
    let token = String(repeating:"f",count:32)
    for (url, secret) in [("http://relay.invalid",token),("https://user:pass@relay.invalid",token),("https://relay.invalid/path",token),("https://relay.invalid?query=1",token),("https://relay.invalid", "short"),("https://relay.invalid",token+"\n")] {
        var rejected = false
        p.check(url, token: secret) { rejected = $0.contains("Enter the HTTPS") }
        precondition(rejected, "Invalid relay configuration must be rejected before networking")
    }
    print("PASS: relay probe rejects HTTP, URL credentials, paths, queries and invalid tokens")
 }
}
