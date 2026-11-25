// Caja de la cara mas grande por cuadro (Vision). Clave = nombre entero del archivo sin .jpg.
// uso: swift caras.swift <carpeta_jpg> <salida.json>
import Foundation
import Vision
import CoreImage
let dir = URL(fileURLWithPath: CommandLine.arguments[1])
let fs = try! FileManager.default.contentsOfDirectory(atPath: dir.path).filter { $0.hasSuffix(".jpg") }.sorted()
var out: [String: [Int]] = [:]
for f in fs {
  autoreleasepool {
    guard let im = CIImage(contentsOf: dir.appendingPathComponent(f)) else { return }
    let W = im.extent.width, H = im.extent.height
    let r = VNDetectFaceRectanglesRequest()
    try? VNImageRequestHandler(ciImage: im, options: [:]).perform([r])
    if let b = (r.results ?? []).max(by: { $0.boundingBox.width < $1.boundingBox.width })?.boundingBox {
      out[String(f.dropLast(4))] = [Int(b.minX * W), Int((1 - b.maxY) * H), Int(b.width * W), Int(b.height * H)]
    }
  }
}
try! JSONSerialization.data(withJSONObject: out, options: [.sortedKeys]).write(to: URL(fileURLWithPath: CommandLine.arguments[2]))
print("caras", out.count, "de", fs.count)
