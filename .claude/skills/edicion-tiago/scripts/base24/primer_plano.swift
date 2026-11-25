// Máscara de "primer plano" (todos los objetos al frente: persona + micrófono + brazo del micrófono) con Vision
// (VNGenerateForegroundInstanceMaskRequest, macOS 14+). Se usa solo para sacar el micrófono, que la máscara de persona
// deja como agujero en el pecho.
// Compilar: swiftc -O primer_plano.swift -o primer_plano
// Uso: primer_plano <salida_dir> <img1.jpg> [img2.jpg ...]  -> <salida_dir>/<nombre>.png (gris, tamaño de la imagen)
import Foundation
import Vision
import CoreImage
import AppKit

let args = CommandLine.arguments
guard args.count >= 3 else { print("uso: primer_plano <salida_dir> <imagenes...>"); exit(1) }
let salida = URL(fileURLWithPath: args[1])
try? FileManager.default.createDirectory(at: salida, withIntermediateDirectories: true)
let ctx = CIContext()
for ruta in args[2...] {
    autoreleasepool {
        let url = URL(fileURLWithPath: ruta)
        guard let img = NSImage(contentsOf: url),
              let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print("no leo \(ruta)"); return }
        let req = VNGenerateForegroundInstanceMaskRequest()
        let h = VNImageRequestHandler(cgImage: cg, options: [:])
        do { try h.perform([req]) } catch { print("error \(ruta): \(error)"); return }
        guard let obs = req.results?.first else { print("sin primer plano: \(ruta)"); return }
        guard let buf = try? obs.generateScaledMaskForImage(forInstances: obs.allInstances, from: h) else { return }
        let ci = CIImage(cvPixelBuffer: buf)
        let gris = CGColorSpaceCreateDeviceGray()
        if let out = ctx.createCGImage(ci, from: ci.extent, format: .L8, colorSpace: gris) {
            let rep = NSBitmapImageRep(cgImage: out)
            let base = url.deletingPathExtension().lastPathComponent
            try? rep.representation(using: .png, properties: [:])?.write(to: salida.appendingPathComponent(base + ".png"))
            print("{\"img\":\"\(base)\",\"instancias\":\(obs.allInstances.count)}")
        }
    }
}
