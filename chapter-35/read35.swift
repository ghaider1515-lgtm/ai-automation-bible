import Foundation
import CoreGraphics
import Vision

enum ScanFailure: Error { case rendering, empty }
let url = URL(fileURLWithPath: "invoice.pdf")
guard let doc = CGPDFDocument(url as CFURL), let page = doc.page(at: 1),
      let ctx = CGContext(data: nil, width: 1500, height: 1500,
         bitsPerComponent: 8, bytesPerRow: 0,
         space: CGColorSpaceCreateDeviceRGB(),
         bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else {
    throw ScanFailure.rendering
}
ctx.setFillColor(red: 1, green: 1, blue: 1, alpha: 1)
ctx.fill(CGRect(x: 0, y: 0, width: 1500, height: 1500))
ctx.scaleBy(x: 1500/360, y: 1500/360)
ctx.drawPDFPage(page)
guard let image = ctx.makeImage() else { throw ScanFailure.rendering }
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.recognitionLanguages = ["en-US"]
request.usesLanguageCorrection = false
try VNImageRequestHandler(cgImage: image, options: [:]).perform([request])
guard let rows = request.results, !rows.isEmpty else { throw ScanFailure.empty }
for row in rows.sorted(by: { $0.boundingBox.midY > $1.boundingBox.midY }) {
    guard let text = row.topCandidates(1).first else { throw ScanFailure.empty }
    print(text.string)
}
