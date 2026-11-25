// Todas las caras de cada cuadro (Vision), para seguir a quien da la charla en un plano abierto.
// uso: swift caras_todas.swift <carpeta_jpg> <salida.json>   ->  {"0001": [[x, y, w, h, confianza], ...], ...} en px
import Foundation
import Vision
import CoreImage
let dir = URL(fileURLWithPath: CommandLine.arguments[1])
let fs = try! FileManager.default.contentsOfDirectory(atPath: dir.path).filter { $0.hasSuffix(".jpg") }.sorted()
var out: [String: [[Double]]] = [:]
for f in fs {
  autoreleasepool {
    guard let im = CIImage(contentsOf: dir.appendingPathComponent(f)) else { return }
    let W = Double(im.extent.width), H = Double(im.extent.height)
    let r = VNDetectFaceRectanglesRequest()
    r.revision = VNDetectFaceRectanglesRequestRevision3
    try? VNImageRequestHandler(ciImage: im, options: [:]).perform([r])
    out[String(f.dropLast(4))] = (r.results ?? []).map { o in
      let b = o.boundingBox
      return [b.minX * W, (1 - b.maxY) * H, b.width * W, b.height * H, Double(o.confidence)]
    }
  }
}
try! JSONSerialization.data(withJSONObject: out, options: [.sortedKeys]).write(to: URL(fileURLWithPath: CommandLine.arguments[2]))
print("cuadros", fs.count, "con cara", out.values.filter { !$0.isEmpty }.count)
