// OCR con Vision + esquinas (para sacar el ángulo). Una línea JSON por imagen.
// Esquinas en fracciones, y desde ARRIBA.
import Foundation
import Vision
import AppKit
for path in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = false
    req.recognitionLanguages = ["en-US", "es-ES"]
    req.minimumTextHeight = 0.015
    let h = VNImageRequestHandler(cgImage: cg, options: [:])
    try? h.perform([req])
    var out: [[String: Any]] = []
    for o in (req.results ?? []) {
        guard let cand = o.topCandidates(1).first else { continue }
        let s = cand.string
        // una caja por palabra
        var idx = s.startIndex
        for w in s.split(separator: " ") {
            guard let r = s.range(of: String(w), range: idx..<s.endIndex) else { continue }
            idx = r.upperBound
            guard let bo = try? cand.boundingBox(for: r) else { continue }
            out.append(["t": String(w), "c": Double(cand.confidence),
                "tl": [Double(bo.topLeft.x), Double(1 - bo.topLeft.y)], "tr": [Double(bo.topRight.x), Double(1 - bo.topRight.y)],
                "bl": [Double(bo.bottomLeft.x), Double(1 - bo.bottomLeft.y)], "br": [Double(bo.bottomRight.x), Double(1 - bo.bottomRight.y)]])
        }
    }
    let obj: [String: Any] = ["img": path, "textos": out]
    if let data = try? JSONSerialization.data(withJSONObject: obj), let str = String(data: data, encoding: .utf8) { print(str) }
}
