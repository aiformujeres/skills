// Recorte de la persona y posición de la cara para una carpeta de cuadros (Vision de Apple, local).
// Uso: recorte_lote <carpeta_cuadros> <carpeta_mascaras> [rapido|equilibrado|preciso]
// Por cada <n>.jpg deja <carpeta_mascaras>/<n>.png (gris: blanco = persona) y al final imprime un JSON por línea:
// {"img": "<n>", "cara": [x, y, w, h]}  (fracciones, y desde ARRIBA; [] si no hay cara)
import Foundation
import Vision
import CoreImage
import AppKit

let args = CommandLine.arguments
guard args.count >= 3 else { print("uso: recorte_lote <cuadros> <mascaras> [calidad]"); exit(1) }
let entrada = URL(fileURLWithPath: args[1]), salida = URL(fileURLWithPath: args[2])
try? FileManager.default.createDirectory(at: salida, withIntermediateDirectories: true)
let calidad: VNGeneratePersonSegmentationRequest.QualityLevel = {
    switch args.count > 3 ? args[3] : "preciso" {
    case "rapido": return .fast
    case "equilibrado": return .balanced
    default: return .accurate
    }
}()
let ctx = CIContext()
let archivos = (try FileManager.default.contentsOfDirectory(atPath: entrada.path))
    .filter { $0.hasSuffix(".jpg") }.sorted()
for nombre in archivos {
    autoreleasepool {
        let url = entrada.appendingPathComponent(nombre)
        guard let img = NSImage(contentsOf: url),
              let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { return }
        let seg = VNGeneratePersonSegmentationRequest()
        seg.qualityLevel = calidad
        seg.outputPixelFormat = kCVPixelFormatType_OneComponent8
        let cara = VNDetectFaceRectanglesRequest()
        let h = VNImageRequestHandler(cgImage: cg, options: [:])
        try? h.perform([seg, cara])
        let base = (nombre as NSString).deletingPathExtension
        if let buf = seg.results?.first?.pixelBuffer {
            var m = CIImage(cvPixelBuffer: buf)
            m = m.transformed(by: CGAffineTransform(scaleX: CGFloat(cg.width) / m.extent.width,
                                                    y: CGFloat(cg.height) / m.extent.height))
            if let out = ctx.createCGImage(m, from: CGRect(x: 0, y: 0, width: cg.width, height: cg.height)) {
                let rep = NSBitmapImageRep(cgImage: out)
                try? rep.representation(using: .png, properties: [:])?
                    .write(to: salida.appendingPathComponent(base + ".png"))
            }
        }
        var c: [Double] = []
        if let f = (cara.results ?? []).max(by: { $0.boundingBox.width < $1.boundingBox.width }) {
            let b = f.boundingBox
            c = [Double(b.minX), Double(1 - b.maxY), Double(b.width), Double(b.height)]
        }
        let obj: [String: Any] = ["img": base, "cara": c]
        if let d = try? JSONSerialization.data(withJSONObject: obj), let s = String(data: d, encoding: .utf8) { print(s) }
    }
}
