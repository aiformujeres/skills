import Foundation
import Vision
import AppKit
// uso: swift caras_boca.swift <carpeta_jpg> <salida.json>
// Todas las caras de cada cuadro (x, y, w, h normalizados, y desde arriba) y qué tan abierta está la boca
// (alto de los labios internos y externos, relativo al alto de la cara). Sirve para saber quién habla:
// la boca del que habla se abre y se cierra; la del que escucha, no.
let args = CommandLine.arguments
let dir = URL(fileURLWithPath: args[1])
let files = try FileManager.default.contentsOfDirectory(atPath: dir.path).filter { $0.hasSuffix(".jpg") }.sorted()
var out: [[String: Any]] = []
func alto(_ r: VNFaceLandmarkRegion2D?) -> Double {
    guard let r = r, r.pointCount > 0 else { return -1 }
    let ys = r.normalizedPoints.map { Double($0.y) }
    return (ys.max() ?? 0) - (ys.min() ?? 0)
}
for f in files {
    guard let img = NSImage(contentsOf: dir.appendingPathComponent(f)),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let h = VNImageRequestHandler(cgImage: cg, options: [:])
    let rq = VNDetectFaceLandmarksRequest()
    try? h.perform([rq])
    var caras: [[String: Any]] = []
    for c in rq.results ?? [] {
        let b = c.boundingBox
        caras.append(["b": [b.minX, 1 - b.maxY, b.width, b.height],
                      "bi": alto(c.landmarks?.innerLips), "be": alto(c.landmarks?.outerLips),
                      "yaw": c.yaw?.doubleValue ?? 0])
    }
    out.append(["f": f, "caras": caras])
}
let data = try JSONSerialization.data(withJSONObject: out, options: [])
try data.write(to: URL(fileURLWithPath: args[2]))
print("listo", out.count)
