import Foundation
import Vision
import AppKit
// uso: swift caras.swift <carpeta_jpg> <salida.json>   caja de la cara más grande (x,y,w,h normalizados, y desde arriba)
let args = CommandLine.arguments
let dir = URL(fileURLWithPath: args[1])
let files = try FileManager.default.contentsOfDirectory(atPath: dir.path).filter { $0.hasSuffix(".jpg") }.sorted()
var out: [[String: Any]] = []
for f in files {
    guard let img = NSImage(contentsOf: dir.appendingPathComponent(f)),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let h = VNImageRequestHandler(cgImage: cg, options: [:])
    let rf = VNDetectFaceRectanglesRequest()
    let rh = VNDetectHumanRectanglesRequest(); rh.upperBodyOnly = true
    try? h.perform([rf, rh])
    var d: [String: Any] = ["f": f]
    if let c = (rf.results ?? []).max(by: { $0.boundingBox.width * $0.boundingBox.height < $1.boundingBox.width * $1.boundingBox.height }) {
        let b = c.boundingBox
        d["cara"] = [b.minX, 1 - b.maxY, b.width, b.height]
    }
    if let c = (rh.results ?? []).max(by: { $0.boundingBox.width * $0.boundingBox.height < $1.boundingBox.width * $1.boundingBox.height }) {
        let b = c.boundingBox
        d["cuerpo"] = [b.minX, 1 - b.maxY, b.width, b.height]
    }
    out.append(d)
}
let data = try JSONSerialization.data(withJSONObject: out, options: [])
try data.write(to: URL(fileURLWithPath: args[2]))
print("listo", out.count)
