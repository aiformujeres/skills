// Dibuja un emoji de Apple (o cualquier texto) a PNG con fondo transparente, por CoreText (Pillow sin raqm no arma banderas).
// Uso: emoji "<texto>" <salida.png> [tamaño=320]
import AppKit
let a = CommandLine.arguments
guard a.count >= 3 else { print("uso: emoji <texto> <salida.png> [px]"); exit(1) }
let px = a.count > 3 ? CGFloat(Double(a[3]) ?? 320) : 320
let s = NSAttributedString(string: a[1], attributes: [.font: NSFont(name: "Apple Color Emoji", size: px)!])
let sz = s.size()
let w = Int(ceil(sz.width)), h = Int(ceil(sz.height))
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: w, pixelsHigh: h, bitsPerSample: 8, samplesPerPixel: 4,
                           hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
s.draw(at: .zero)
NSGraphicsContext.restoreGraphicsState()
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[2]))
