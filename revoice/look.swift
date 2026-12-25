import Vision
import AppKit
// prints: file <tab> faces "x,y,w,h,rollDegrees" ; ... <tab> text / text
for p in CommandLine.arguments.dropFirst() {
  guard let i = NSImage(contentsOfFile:p), let c = i.cgImage(forProposedRect:nil,context:nil,hints:nil) else { continue }
  let f = VNDetectFaceRectanglesRequest(); let t = VNRecognizeTextRequest(); t.recognitionLevel = .accurate
  try? VNImageRequestHandler(cgImage:c).perform(p.contains("/face") ? [f] : [t])
  let s=(f.results ?? []).map{ o in let b=o.boundingBox; return String(format:"%.3f,%.3f,%.3f,%.3f,%.0f",b.midX,1-b.midY,b.width,b.height,(o.roll?.doubleValue ?? 0)*57.3)}.joined(separator:";")
  let w=(t.results ?? []).compactMap{ $0.topCandidates(1).first?.string }.joined(separator:" / ")
  print((p as NSString).lastPathComponent+"\t"+s+"\t"+w)
}
