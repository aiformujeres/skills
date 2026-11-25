// Mascaras de cada objeto en primer plano (persona, microfono, brazo) con el motor de vision de macOS.
// uso: swift instancias.swift <imagen> <carpeta_salida>   deja inst_<n>.png y todas.png
import CoreImage
import Foundation
import Vision

let a = CommandLine.arguments
let url = URL(fileURLWithPath: a[1]); let sal = URL(fileURLWithPath: a[2])
try? FileManager.default.createDirectory(at: sal, withIntermediateDirectories: true)
let img = CIImage(contentsOf: url)!
let h = VNImageRequestHandler(ciImage: img)
let r = VNGenerateForegroundInstanceMaskRequest()
try h.perform([r])
guard let obs = r.results?.first else { print("sin resultados"); exit(1) }
let ctx = CIContext()
print("instancias", obs.allInstances.count)
func guardar(_ set: IndexSet, _ nombre: String) throws {
    let buf = try obs.generateScaledMaskForImage(forInstances: set, from: h)
    let m = CIImage(cvPixelBuffer: buf)
    try ctx.writePNGRepresentation(of: m, to: sal.appendingPathComponent(nombre), format: .L8, colorSpace: CGColorSpaceCreateDeviceGray())
}
for i in obs.allInstances { try guardar(IndexSet(integer: i), "inst_\(i).png") }
try guardar(obs.allInstances, "todas.png")
print("listo")
