import Foundation

/// Foreground permission/setup check; never joins the keyboard lease or receives typing commands.
final class RelayProbe: NSObject, URLSessionTaskDelegate {
    private var session: URLSession?
    private var task: URLSessionDataTask?
    func check(_ raw: String, token: String, completion: @escaping (String) -> Void) {
        cancel()
        guard let url = URL(string: raw), url.scheme == "https", url.host != nil,
              url.user == nil, url.password == nil, url.query == nil, url.fragment == nil,
              url.path.isEmpty || url.path == "/", token.count >= 32,
              !token.contains("\r"), !token.contains("\n") else { completion("Enter the HTTPS relay root URL and keyboard token"); return }
        let config = URLSessionConfiguration.ephemeral
        config.timeoutIntervalForRequest = 8; config.timeoutIntervalForResource = 10
        config.httpCookieStorage = nil; config.httpShouldSetCookies = false; config.urlCache = nil
        let active = URLSession(configuration: config, delegate: self, delegateQueue: nil)
        session = active
        var request = URLRequest(url: url.appendingPathComponent("health"))
        request.httpMethod = "POST"; request.httpBody = Data("{}".utf8)
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        task = active.dataTask(with: request) { [weak self] data, response, error in
            let code = (response as? HTTPURLResponse)?.statusCode
            let ready = data.flatMap { $0.count <= 4096 ? (try? JSONSerialization.jsonObject(with: $0)) as? [String: Any] : nil }?["ready"] as? Bool
            DispatchQueue.main.async {
                guard self?.session === active else { return }
                completion(error == nil && code == 200 && ready == true
                    ? "Relay verified. Copy settings, then enable Remote in the keyboard."
                    : "Relay check failed. Allow Local Network in iOS Settings and verify the HTTPS certificate, URL and keyboard token.")
                self?.cancel()
            }
        }
        task?.resume()
    }
    private func cancel() { task?.cancel(); task = nil; session?.invalidateAndCancel(); session = nil }
    func urlSession(_ session: URLSession, task: URLSessionTask, willPerformHTTPRedirection response: HTTPURLResponse, newRequest request: URLRequest, completionHandler: @escaping (URLRequest?) -> Void) { completionHandler(nil) }
}
