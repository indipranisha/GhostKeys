import Foundation
@main struct Driver {
 static func main() {
    let r = ReceiverProtocol(); var output = ""
    r.available = { true }; r.insert = { output += $0 }; r.delete = { if !output.isEmpty { output.removeLast() } }
    while let line = readLine() {
        do {
            let d = try JSONSerialization.jsonObject(with: Data(line.utf8)) as! [String:Any]
            let path = d["path"] as! String
            var reply = try r.process(path,d["data"] as! [String:Any])
            if path == "/stop" { reply["fixture_output"] = output }
            let data = try JSONSerialization.data(withJSONObject:reply)
            print(String(data:data,encoding:.utf8)!); fflush(stdout)
        } catch { print("{\"error\":\"rejected\"}"); fflush(stdout) }
    }
 }
}
