// Recorte de la persona cuadro por cuadro con el motor de vision de macOS (el de FaceTime), sin instalar nada.
// 30/09/26: para poner graficos DETRAS de la persona (profundidad, estilo Heras).
// uso: swift silueta.swift <carpeta_cuadros_jpg_o_png> <carpeta_salida_mascaras>
// Deja una mascara PNG en grises (blanco = persona) por cuadro, del mismo tamano que el cuadro.
import CoreImage
import Foundation
import Vision

let args = CommandLine.arguments
guard args.count >= 3 else { print("uso: swift silueta.swift <cuadros> <salida>"); exit(1) }
let entrada = URL(fileURLWithPath: args[1])
let salida = URL(fileURLWithPath: args[2])
try? FileManager.default.createDirectory(at: salida, withIntermediateDirectories: true)
let archivos = try FileManager.default.contentsOfDirectory(at: entrada, includingPropertiesForKeys: nil)
    .filter { ["jpg", "jpeg", "png"].contains($0.pathExtension.lowercased()) }
    .sorted { $0.lastPathComponent < $1.lastPathComponent }

let contexto = CIContext()
let pedido = VNGeneratePersonSegmentationRequest()
pedido.qualityLevel = .accurate
pedido.outputPixelFormat = kCVPixelFormatType_OneComponent8
let secuencia = VNSequenceRequestHandler()   // con estado: la mascara no titila entre cuadros

var hechos = 0
for archivo in archivos {
    autoreleasepool {
        guard let imagen = CIImage(contentsOf: archivo) else { return }
        do { try secuencia.perform([pedido], on: imagen) } catch { print("error", archivo.lastPathComponent); return }
        guard let buffer = pedido.results?.first?.pixelBuffer else { return }
        var mascara = CIImage(cvPixelBuffer: buffer)
        let sx = imagen.extent.width / mascara.extent.width
        let sy = imagen.extent.height / mascara.extent.height
        mascara = mascara.transformed(by: CGAffineTransform(scaleX: sx, y: sy))
        let destino = salida.appendingPathComponent(archivo.deletingPathExtension().lastPathComponent + ".png")
        try? contexto.writePNGRepresentation(of: mascara, to: destino, format: .L8,
                                             colorSpace: CGColorSpaceCreateDeviceGray())
        hechos += 1
    }
}
print("listo", hechos, "mascaras")
