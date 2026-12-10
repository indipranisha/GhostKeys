import Foundation

/// Receiver-paced jobs: at most 128 Unicode scalars in flight; never replay uncertain input.
enum BatchPlayback {
    static func negotiatedSize(_ size:Int,features:Set<String>) throws -> Int {
        guard (2...128).contains(size), features.contains("humanised_batch_v2") else { throw GhostKeysError.invalid("Update receiver for Batch mode; choose 2–128 characters.") }
        return min(size,features.contains("batch_128_v1") ? 128 : 64)
    }
    static func run(transport: SSHTransport, session: String, text: String, size: Int,
                    options: [String:Any], stopped: () -> Bool, paused: () -> Bool,
                    progress: (Int) -> Void) throws {
        let limit=try negotiatedSize(size,features:transport.features)
        let chars=text.unicodeScalars.map(String.init)
        var cursor=0;var job:String?;var count=0;var acknowledged=0;var remotePaused=false
        while cursor<chars.count || job != nil {
            if stopped() { return }
            let waiting=paused()
            if waiting != remotePaused {
                let reply=try transport.request("batch_control",data:["session":session,"paused":waiting])
                guard reply["paused"] as? Bool == waiting else { throw GhostKeysError.invalid("Ambiguous pause acknowledgement") }
                remotePaused=waiting
            }
            var reply:[String:Any]
            if job == nil {
                if waiting { _ = try transport.request("heartbeat");Thread.sleep(forTimeInterval:0.1);continue }
                count=min(limit,chars.count-cursor);acknowledged=0
                reply=try transport.request("batch_submit",data:["session":session,"index":cursor,"text":chars[cursor..<(cursor+count)].joined(),"options":options,"final":cursor+count==chars.count])
                job=reply["id"] as? String
                guard job != nil else { throw GhostKeysError.invalid("Batch acknowledgement lost; inspect destination") }
            } else { reply=try transport.request("batch_status",data:["session":session,"id":job!]) }
            guard reply["id"] as? String == job, reply["index"] as? Int == cursor,
                  let applied=reply["applied"] as? Int, (acknowledged...count).contains(applied),
                  reply["next_index"] as? Int == cursor+applied, let state=reply["state"] as? String,
                  ["running","done","error","cancelled"].contains(state),
                  reply["complete"] as? Bool == (state=="done"), state != "done" || applied==count else {
                throw GhostKeysError.invalid("Ambiguous batch progress; inspect destination before restarting")
            }
            acknowledged=applied;progress(cursor+applied)
            guard state != "error", state != "cancelled" else { throw GhostKeysError.invalid(reply["error"] as? String ?? "Session ended; inspect destination") }
            if state=="done" { cursor+=applied;job=nil } else { Thread.sleep(forTimeInterval:0.1) }
        }
    }
}
