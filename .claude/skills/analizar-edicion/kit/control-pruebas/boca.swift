// Apertura de la boca cuadro por cuadro (Vision): ./boca <carpeta_jpg> > boca.txt
// Una línea por cuadro: indice apertura (alto de los labios internos / alto de la cara), o -1 si no hay cara.
import Foundation
import Vision
import AppKit

let dir = URL(fileURLWithPath: CommandLine.arguments[1])
let fm = FileManager.default
let archivos = try! fm.contentsOfDirectory(atPath: dir.path).filter { $0.hasSuffix(".jpg") }.sorted()
for (i, a) in archivos.enumerated() {
    guard let img = NSImage(contentsOf: dir.appendingPathComponent(a)),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print(i, -1); continue }
    let req = VNDetectFaceLandmarksRequest()
    let h = VNImageRequestHandler(cgImage: cg, options: [:])
    try? h.perform([req])
    guard let cara = (req.results ?? []).max(by: { $0.boundingBox.height < $1.boundingBox.height }),
          let lab = cara.landmarks?.innerLips else { print(i, -1); continue }
    let ys = lab.normalizedPoints.map { $0.y }
    let ap = (ys.max()! - ys.min()!) * cara.boundingBox.height
    print(i, String(format: "%.5f", ap / cara.boundingBox.height))
}
