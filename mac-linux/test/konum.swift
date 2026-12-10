// Test yardimcisi: widget'in tasarim koordinatini (sag kenardan x, ustten y) ekran noktasina cevirir.
// Kullanim: swift konum.swift 48 52   ->  "1300,120"
import Cocoa
let s = NSScreen.main!
let vf = s.visibleFrame, f = s.frame
let elle = Double(ProcessInfo.processInfo.environment["OLCEK"] ?? "") ?? 0
let z = elle > 0 ? CGFloat(elle) : max(0.45, min(1.3, min(f.width / 2115, f.height / 1155)))   // Widget.swift ile ayni
let sag = vf.maxX - 24, ust = f.height - vf.maxY + 24                // pencerenin sag ust kosesi (sol ust kokenli)
let a = CommandLine.arguments.dropFirst().compactMap { Double($0) }
print("\(Int(sag - CGFloat(a[0]) * z)),\(Int(ust + CGFloat(a[1]) * z))")
