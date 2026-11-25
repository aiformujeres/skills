// OCR con Vision de Apple. Uso: ocr <img1> [<img2> ...]
// Imprime una línea JSON por imagen: {"img": ..., "textos": [{"t": texto, "c": confianza, "x","y","w","h"}]}
// x, y, w, h en fracciones de la imagen, con y medido desde ARRIBA (Vision lo da desde abajo).
import Foundation
import Vision
import AppKit

for path in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        print("{\"img\": \"\(path)\", \"error\": \"no se pudo leer\"}")
        continue
    }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = false
    req.recognitionLanguages = ["en-US", "es-ES"]
    req.minimumTextHeight = 0.008
    let h = VNImageRequestHandler(cgImage: cg, options: [:])
    try? h.perform([req])
    var out: [[String: Any]] = []
    for o in (req.results ?? []) {
        guard let cand = o.topCandidates(1).first else { continue }
        let b = o.boundingBox
        out.append(["t": cand.string, "c": Double(cand.confidence),
                    "x": Double(b.minX), "y": Double(1 - b.maxY), "w": Double(b.width), "h": Double(b.height)])
    }
    let obj: [String: Any] = ["img": path, "textos": out]
    if let data = try? JSONSerialization.data(withJSONObject: obj), let s = String(data: data, encoding: .utf8) {
        print(s)
    }
}
