import Foundation
import PDFKit

let args = CommandLine.arguments
let inBase = args.count > 1 ? args[1] : "data/pdfs"
let outBase = args.count > 2 ? args[2] : "data/text"
let fm = FileManager.default

let years = args.count > 3 ? Array(args.dropFirst(3)) : ((try? fm.contentsOfDirectory(atPath: inBase)) ?? []).sorted()
for year in years {
    let inDir = "\(inBase)/\(year)"
    var isDir: ObjCBool = false
    guard fm.fileExists(atPath: inDir, isDirectory: &isDir), isDir.boolValue else { continue }
    let outDir = "\(outBase)/\(year)"
    try? fm.createDirectory(atPath: outDir, withIntermediateDirectories: true)
    let files = (try? fm.contentsOfDirectory(atPath: inDir)) ?? []
    for file in files.sorted() where file.lowercased().hasSuffix(".pdf") {
        let inPath = "\(inDir)/\(file)"
        let outPath = "\(outDir)/\(file).txt"
        if let doc = PDFDocument(url: URL(fileURLWithPath: inPath)) {
            var fullText = ""
            for i in 0..<doc.pageCount {
                if let page = doc.page(at: i), let str = page.string {
                    fullText += "--- PAGE \(i+1) ---\n\(str)\n"
                }
            }
            try? fullText.write(toFile: outPath, atomically: true, encoding: .utf8)
        }
    }
}
print("Done extracting PDFs.")
