// 生成分享卡片：swift scripts/make-og.swift（在 site/ 下运行），输出到 public/og/
import AppKit

let W: CGFloat = 1200, H: CGFloat = 630
let colors: [String: NSColor] = [
  "CLI": NSColor(srgbRed: 0, green: 0.478, blue: 1, alpha: 1),
  "TUI": NSColor(srgbRed: 0.686, green: 0.322, blue: 0.871, alpha: 1),
  "GUI": NSColor(srgbRed: 0.204, green: 0.659, blue: 0.325, alpha: 1),
]
let labels = ["CLI": "命令行", "TUI": "终端面板", "GUI": "桌面软件"]

func draw(_ text: String, size: CGFloat, weight: NSFont.Weight, color: NSColor, in rect: NSRect) {
  let p = NSMutableParagraphStyle(); p.lineSpacing = size * 0.18; p.lineBreakMode = .byWordWrapping
  (text as NSString).draw(with: rect, options: [.usesLineFragmentOrigin], attributes: [
    .font: NSFont.systemFont(ofSize: size, weight: weight), .foregroundColor: color, .paragraphStyle: p])
}

func card(kind: String?, number: String?, title: String, out: String) {
  let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(W), pixelsHigh: Int(H), bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
  NSGraphicsContext.saveGraphicsState()
  NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
  NSColor(srgbRed: 0.984, green: 0.984, blue: 0.992, alpha: 1).setFill()
  NSRect(x: 0, y: 0, width: W, height: H).fill()
  let fg = NSColor(srgbRed: 0.114, green: 0.114, blue: 0.122, alpha: 1)
  let muted = NSColor(srgbRed: 0.431, green: 0.431, blue: 0.451, alpha: 1)
  draw("Mac 软件周刊", size: 34, weight: .semibold, color: fg, in: NSRect(x: 80, y: H - 130, width: 900, height: 50))
  draw("woodui.com/weekly", size: 26, weight: .regular, color: muted, in: NSRect(x: 80, y: 60, width: 600, height: 40))
  if let kind, let number, let c = colors[kind] {
    let badge = "\(kind) · \(labels[kind]!)"
    let font = NSFont.systemFont(ofSize: 28, weight: .semibold)
    let bw = (badge as NSString).size(withAttributes: [.font: font]).width + 44
    let br = NSRect(x: 80, y: H - 230, width: bw, height: 52)
    c.withAlphaComponent(0.13).setFill(); NSBezierPath(roundedRect: br, xRadius: 26, yRadius: 26).fill()
    draw(badge, size: 28, weight: .semibold, color: c, in: br.insetBy(dx: 22, dy: 9))
    draw("第 \(number) 期", size: 28, weight: .medium, color: muted, in: NSRect(x: 80 + bw + 20, y: H - 221, width: 300, height: 44))
    draw(title, size: 60, weight: .bold, color: fg, in: NSRect(x: 80, y: 120, width: W - 160, height: 250))
  } else {
    draw("只推真正值得装的 Mac 工具", size: 66, weight: .bold, color: fg, in: NSRect(x: 80, y: 250, width: W - 160, height: 120))
    draw("周一命令行 · 周三终端面板 · 周五桌面软件", size: 32, weight: .medium, color: muted, in: NSRect(x: 80, y: 180, width: W - 160, height: 50))
  }
  NSGraphicsContext.restoreGraphicsState()
  try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: out))
}

card(kind: nil, number: nil, title: "", out: "public/og/default.png")
let dir = "../issues"
for f in try! FileManager.default.contentsOfDirectory(atPath: dir).sorted() where f.hasSuffix(".md") {
  let first = try! String(contentsOfFile: "\(dir)/\(f)", encoding: .utf8).components(separatedBy: "\n")[0]
  let re = try! NSRegularExpression(pattern: #"^# Issue #(\d+) \[(CLI|TUI|GUI)\] (.+)$"#)
  guard let m = re.firstMatch(in: first, range: NSRange(first.startIndex..., in: first)) else { continue }
  let g = { (i: Int) in String(first[Range(m.range(at: i), in: first)!]) }
  card(kind: g(2), number: g(1), title: g(3), out: "public/og/\(g(1)).png")
  print("og/\(g(1)).png")
}
