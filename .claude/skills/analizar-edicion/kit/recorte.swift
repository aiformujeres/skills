// Recorte de la persona con Vision de Apple (sin instalar nada).
// Uso: recorte <entrada.jpg> <mascara.png> [rapido|equilibrado|preciso]
// Deja una máscara en escala de grises del tamaño de la imagen: blanco = persona.
import Foundation
import Vision
import CoreImage
import AppKit

let args = CommandLine.arguments
guard args.count >= 3, let img = NSImage(contentsOfFile: args[1]),
      let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
    print("uso: recorte <entrada.jpg> <mascara.png> [rapido|equilibrado|preciso]"); exit(1)
}
let req = VNGeneratePersonSegmentationRequest()
switch args.count > 3 ? args[3] : "preciso" {
case "rapido": req.qualityLevel = .fast
case "equilibrado": req.qualityLevel = .balanced
default: req.qualityLevel = .accurate
}
req.outputPixelFormat = kCVPixelFormatType_OneComponent8
let h = VNImageRequestHandler(cgImage: cg, options: [:])
do { try h.perform([req]) } catch { print("error: \(error)"); exit(1) }
guard let buf = req.results?.first?.pixelBuffer else { print("sin persona"); exit(1) }
var mask = CIImage(cvPixelBuffer: buf)
let sx = CGFloat(cg.width) / mask.extent.width, sy = CGFloat(cg.height) / mask.extent.height
mask = mask.transformed(by: CGAffineTransform(scaleX: sx, y: sy))
let ctx = CIContext()
guard let out = ctx.createCGImage(mask, from: CGRect(x: 0, y: 0, width: cg.width, height: cg.height)) else { exit(1) }
let rep = NSBitmapImageRep(cgImage: out)
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: args[2]))
print("ok \(cg.width)x\(cg.height)")
