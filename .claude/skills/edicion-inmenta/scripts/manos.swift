// Punta del índice, del pulgar y muñeca por cuadro con Vision (VNDetectHumanHandPoseRequest).
// uso: swift manos.swift <carpeta_cuadros> <desde> <hasta> <salida.json>   (desde/hasta = número de archivo NNNN)
import Foundation
import Vision
import AppKit
let a = CommandLine.arguments
let dir = URL(fileURLWithPath: a[1]); let d = Int(a[2])!, h = Int(a[3])!
var out: [String: Any] = [:]
for n in d...h {
    let url = dir.appendingPathComponent(String(format: "%04d.jpg", n))
    guard let img = NSImage(contentsOf: url), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let W = Double(cg.width), H = Double(cg.height)
    let req = VNDetectHumanHandPoseRequest(); req.maximumHandCount = 2
    try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
    var manos: [[String: Any]] = []
    for obs in req.results ?? [] {
        var m: [String: Any] = [:]
        for (k, j) in [("indice", VNHumanHandPoseObservation.JointName.indexTip), ("pulgar", .thumbTip), ("muneca", .wrist), ("medio", .middleMCP)] {
            if let p = try? obs.recognizedPoint(j), p.confidence > 0.3 {
                m[k] = [p.location.x * W, (1 - p.location.y) * H, Double(p.confidence)]
            }
        }
        if !m.isEmpty { manos.append(m) }
    }
    out[String(format: "%04d", n)] = manos
}
let data = try! JSONSerialization.data(withJSONObject: out, options: [.sortedKeys])
try! data.write(to: URL(fileURLWithPath: a[4]))
print("listo", out.count)
