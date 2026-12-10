import Foundation
import NIOCore
import NIOPosix
import NIOSSH

struct ConnectionProfile: Codable {
    var host = ""
    var sshPort = 22
    var username = ""
    var receiverPort = 8765
    var trustedHostKey = ""
}

enum GhostKeysError: LocalizedError {
    case invalid(String)
    var errorDescription: String? { if case .invalid(let message) = self { return message }; return nil }
}

private final class PinnedHostKey: NIOSSHClientServerAuthenticationDelegate {
    private let expected: NIOSSHPublicKey
    init(_ string: String) throws { expected = try NIOSSHPublicKey(openSSHPublicKey: string) }
    func validateHostKey(hostKey: NIOSSHPublicKey, validationCompletePromise: EventLoopPromise<Void>) {
        if hostKey == expected { validationCompletePromise.succeed(()) }
        else { validationCompletePromise.fail(GhostKeysError.invalid("SSH host key differs from the trusted key. Connection refused.")) }
    }
}

private final class PasswordAuthentication: NIOSSHClientUserAuthenticationDelegate {
    let username: String
    let password: String
    init(username: String, password: String) { self.username = username; self.password = password }
    func nextAuthenticationType(availableMethods: NIOSSHAvailableUserAuthenticationMethods,
                                nextChallengePromise: EventLoopPromise<NIOSSHUserAuthenticationOffer?>) {
        guard availableMethods.contains(.password) else {
            nextChallengePromise.fail(GhostKeysError.invalid("This SSH server does not offer password authentication."))
            return
        }
        nextChallengePromise.succeed(NIOSSHUserAuthenticationOffer(
            username: username, serviceName: "", offer: .password(.init(password: password))))
    }
}

private final class HTTPReplyHandler: ChannelInboundHandler {
    typealias InboundIn = SSHChannelData
    private let request: String
    private let completion: EventLoopPromise<Data>
    private var response = Data()
    private var completed = false
    init(request: String, completion: EventLoopPromise<Data>) {
        self.request = request
        self.completion = completion
    }
    func channelActive(context: ChannelHandlerContext) {
        var buffer = context.channel.allocator.buffer(capacity: request.utf8.count)
        buffer.writeString(request)
        context.writeAndFlush(NIOAny(SSHChannelData(type: .channel, data: .byteBuffer(buffer))), promise: nil)
        context.fireChannelActive()
    }
    func channelRead(context: ChannelHandlerContext, data: NIOAny) {
        let part = unwrapInboundIn(data)
        guard part.type == .channel else { return }
        if case .byteBuffer(let buffer) = part.data { response.append(contentsOf: buffer.readableBytesView) }
        if response.count > 70_000 {
            finish(error: GhostKeysError.invalid("Receiver reply exceeded size limit"))
            context.close(promise: nil)
        }
    }
    func channelInactive(context: ChannelHandlerContext) {
        finish()
        context.fireChannelInactive()
    }
    func errorCaught(context: ChannelHandlerContext, error: Error) {
        finish(error: error)
        context.close(promise: nil)
    }
    func timeout(_ channel: Channel) {
        finish(error: GhostKeysError.invalid("Receiver did not reply in time"))
        channel.close(promise: nil)
    }
    private func finish(error: Error? = nil) {
        guard !completed else { return }
        completed = true
        if let error { completion.fail(error) } else { completion.succeed(response) }
    }
}

/// Completion and timeout both run on the parent's event loop.
private final class ChannelOpenResult {
    let promise: EventLoopPromise<Channel>
    private var finished = false
    init(promise: EventLoopPromise<Channel>) { self.promise = promise }
    @discardableResult func finish(_ result: Result<Channel, Error>) -> Bool {
        guard !finished else { if case .success(let lateChannel) = result { lateChannel.close(promise: nil) }; return false }
        finished = true; promise.completeWith(result); return true
    }
}

/// One SSH connection, with each authenticated receiver request sent through its own direct-tcpip child channel.
final class SSHTransport {
    private(set) var features=Set<String>()
    private let group: MultiThreadedEventLoopGroup
    private let parent: Channel
    private let ssh: NIOSSHHandler
    private let token: String
    private let receiverPort: Int
    private let identity = UUID().uuidString + UUID().uuidString

    /// Validate before opening a socket; each failure identifies only its own field.
    static func validateSettings(profile:ConnectionProfile,password:String,token:String) throws {
        guard !profile.host.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty else {
            throw GhostKeysError.invalid("Receiver address is required.")
        }
        guard (1...65535).contains(profile.sshPort), (1...65535).contains(profile.receiverPort) else {
            throw GhostKeysError.invalid("SSH and receiver ports must be between 1 and 65535.")
        }
        guard !profile.username.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty else {
            throw GhostKeysError.invalid("SSH username is required.")
        }
        guard !password.isEmpty else { throw GhostKeysError.invalid("SSH password is required.") }
        guard !profile.trustedHostKey.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty else {
            throw GhostKeysError.invalid("Trusted SSH host public key is required.")
        }
        do { _ = try NIOSSHPublicKey(openSSHPublicKey:profile.trustedHostKey) }
        catch { throw GhostKeysError.invalid("Trusted SSH host public key is invalid.") }
        guard (32...256).contains(token.utf8.count), token.utf8.allSatisfy({
            (48...57).contains($0) || (65...90).contains($0) || (97...122).contains($0) || $0 == 45 || $0 == 95
        }) else { throw GhostKeysError.invalid("Receiver token format is invalid.") }
    }

    init(profile: ConnectionProfile, password: String, token: String) throws {
        try Self.validateSettings(profile:profile,password:password,token:token)
        self.token = token
        self.receiverPort = profile.receiverPort
        let pinned = try PinnedHostKey(profile.trustedHostKey)
        let auth = PasswordAuthentication(username: profile.username, password: password)
        group = MultiThreadedEventLoopGroup(numberOfThreads: 1)
        do {
            parent = try ClientBootstrap(group: group)
                .channelInitializer { channel in
                    channel.pipeline.addHandler(NIOSSHHandler(
                        role: .client(.init(userAuthDelegate: auth, serverAuthDelegate: pinned)),
                        allocator: channel.allocator, inboundChildChannelInitializer: nil))
                }
                .connectTimeout(.seconds(5))
                .connect(host: profile.host, port: profile.sshPort).wait()
            ssh = try parent.pipeline.handler(type: NIOSSHHandler.self).wait()
            let info = try request("connect", data: ["peer": ["sender_os": "iOS", "sender_version": "2.5.0", "sender_device": "iPhone or iPad"]])
            features = Set(info["features"] as? [String] ?? [])
            guard features.isSuperset(of: ["persistent_arming_v2", "remote_arm", "transfer_stats_v1", "corrected_key"]) else {
                throw GhostKeysError.invalid("Update the receiver before connecting.")
            }
        } catch {
            try? group.syncShutdownGracefully()
            if let sshError = error as? NIOSSHError {
                throw GhostKeysError.invalid("SSH connection failed: \(sshError)")
            }
            throw error
        }
    }

    func request(_ path: String, data: [String: Any] = [:]) throws -> [String: Any] {
        var payload = data
        payload["client_id"] = identity
        let body = try JSONSerialization.data(withJSONObject: payload)
        guard let json = String(data: body, encoding: .utf8), body.count <= 4096 else {
            throw GhostKeysError.invalid("Invalid request size")
        }
        let request = "POST /\(path) HTTP/1.1\r\nHost: 127.0.0.1\r\nAuthorization: Bearer \(token)\r\nContent-Type: application/json\r\nContent-Length: \(body.count)\r\nConnection: close\r\n\r\n\(json)"
        let promise = parent.eventLoop.makePromise(of: Channel.self)
        let reply = parent.eventLoop.makePromise(of: Data.self)
        let handler = HTTPReplyHandler(request: request, completion: reply)
        let origin = try parent.localAddress ?? SocketAddress(ipAddress: "127.0.0.1", port: 0)
        let channelType = SSHChannelType.DirectTCPIP(targetHost: "127.0.0.1", targetPort: receiverPort, originatorAddress: origin)
        let opened = ChannelOpenResult(promise: parent.eventLoop.makePromise(of: Channel.self))
        let openTimer = parent.eventLoop.scheduleTask(in: .seconds(8)) {
            if opened.finish(.failure(GhostKeysError.invalid("SSH channel creation timed out"))) { self.parent.close(promise: nil) }
        }
        promise.futureResult.whenComplete { result in opened.finish(result) }
        parent.eventLoop.execute {
            self.ssh.createChannel(promise, channelType: .directTCPIP(channelType)) { child, kind in
                guard case .directTCPIP = kind else { return child.eventLoop.makeFailedFuture(GhostKeysError.invalid("Unexpected SSH channel")) }
                return child.pipeline.addHandler(handler)
            }
        }
        let child: Channel
        do { child = try opened.promise.futureResult.wait(); openTimer.cancel() }
        catch { openTimer.cancel(); throw error }
        let timer = child.eventLoop.scheduleTask(in: .seconds(8)) { handler.timeout(child) }
        defer { timer.cancel(); child.close(promise: nil) }
        let raw = try reply.futureResult.wait()
        guard let marker = raw.range(of: Data("\r\n\r\n".utf8)),
              let head = String(data: raw[..<marker.lowerBound], encoding: .ascii),
              let object = try JSONSerialization.jsonObject(with: raw[marker.upperBound...]) as? [String: Any] else {
            throw GhostKeysError.invalid("Invalid receiver response")
        }
        guard head.hasPrefix("HTTP/1.1 200 ") || head.hasPrefix("HTTP/1.0 200 ") else {
            throw GhostKeysError.invalid(object["error"] as? String ?? "Receiver rejected request")
        }
        return object
    }

    func close() {
        _ = try? request("disconnect")
        _ = try? parent.close().wait()
        try? group.syncShutdownGracefully()
    }
}
