import Foundation

/// HTTPS only, standard system certificate validation, no redirects, no retries of input operations.
final class RelayClient: NSObject, URLSessionTaskDelegate {
    private var task: URLSessionDataTask?
    private var running = false
    private var generation = UUID()
    private let device = UUID().uuidString
    private var lastID: String?
    private var lastReply: [String: Any]?
    private var session: URLSession?
    private func makeSession() -> URLSession {
        let c = URLSessionConfiguration.ephemeral
        c.timeoutIntervalForRequest = 5; c.timeoutIntervalForResource = 6
        c.urlCache = nil; c.httpCookieStorage = nil; c.httpShouldSetCookies = false
        return URLSession(configuration: c, delegate: self, delegateQueue: nil)
    }

    var handle: ((String, [String: Any]) throws -> [String: Any])?
    var status: ((String) -> Void)?
    func start(url: URL, token: String) {
        stop()
        guard url.scheme == "https", url.host != nil, url.user == nil, url.password == nil,
              url.query == nil, url.fragment == nil, token.count >= 32, !token.contains("\n"), !token.contains("\r") else { status?("Enter an HTTPS relay URL and token (32+ characters)"); return }
        session = makeSession()
        running = true; generation = UUID(); poll(url: url.appendingPathComponent("poll"), token: token, generation: generation)
    }
    func stop() { running = false; generation = UUID(); task?.cancel(); task = nil; session?.invalidateAndCancel(); session = nil; lastID = nil; lastReply = nil }
    private func poll(url: URL, token: String, generation: UUID) {
        guard running, self.generation == generation else { return }
        var request = URLRequest(url: url); request.httpMethod = "POST"
        request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        var body: [String: Any] = ["device":device]
        if let lastID, let lastReply { body["ack"] = ["id":lastID,"reply":lastReply] }
        request.httpBody = try? JSONSerialization.data(withJSONObject: body)
        task = session?.dataTask(with: request) { [weak self] data, response, error in
            DispatchQueue.main.async {
                guard let self, self.running, self.generation == generation else { return }
                guard error == nil, let response = response as? HTTPURLResponse, response.statusCode == 200,
                      let data, data.count <= 16384, let object = (try? JSONSerialization.jsonObject(with: data)) as? [String: Any] else {
                    self.stop(); self.status?("Relay lost. Review text and reconnect; commands are not retried."); return
                }
                if let id = object["id"] as? String, id != self.lastID {
                    guard let expiry = object["expires"] as? Double, Date().timeIntervalSince1970 < expiry,
                          let path = object["path"] as? String, let payload = object["data"] as? [String: Any] else {
                        self.stop(); self.status?("Expired or invalid command; reconnect"); return
                    }
                    self.lastID = id
                    do { self.lastReply = try self.handle?(path, payload) ?? ["error":"Keyboard unavailable"] }
                    catch { self.lastReply = ["error":error.localizedDescription] }
                }
                self.status?("Relay connected — remote input enabled")
                self.poll(url: url, token: token, generation: generation)
            }
        }
        task?.resume()
    }
    func urlSession(_ session: URLSession, task: URLSessionTask, willPerformHTTPRedirection response: HTTPURLResponse, newRequest request: URLRequest, completionHandler: @escaping (URLRequest?) -> Void) { completionHandler(nil) }
    deinit { task?.cancel(); session?.invalidateAndCancel() }
}
