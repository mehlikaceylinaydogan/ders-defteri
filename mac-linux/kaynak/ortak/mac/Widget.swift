// Masaustu widget kabugu (macOS). Takvim Defteri, Ders Defteri, Aliskanlik Defteri ve Yapiskan Not ortak kullanir.
// Ek uygulama gerektirmez: cercevesiz, seffaf, masaustunde duran kucuk bir pencere. Widget'in kendisi
// Resources/web/index.html; ayarlari Resources/web/uygulama.json (ad, kimlik, boyutlar, izinli adresler).
//
// Derleme (kur.sh bunu yapar):
//   swiftc -O -swift-version 5 Widget.swift -framework Cocoa -framework WebKit -o <Ad>

import Cocoa
import WebKit

final class WidgetWindow: NSWindow {
    override var canBecomeKey: Bool { true }
    override var canBecomeMain: Bool { true }
}

// Uygulama arka plandayken de ilk tiklama dogrudan widgeta gitsin
final class WidgetWebView: WKWebView {
    override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }
}

struct Ayar {
    var ad = "Widget", kimlik = "io.github.widget", simge = "📌"
    var httpOnek: [String] = []
    var acik = NSSize(width: 440, height: 760), kapali = NSSize(width: 96, height: 100)
    var acikkenUstte = true

    static func oku(_ url: URL) -> Ayar {
        var a = Ayar()
        guard let d = try? Data(contentsOf: url), let o = (try? JSONSerialization.jsonObject(with: d)) as? [String: Any] else { return a }
        a.ad = o["ad"] as? String ?? a.ad
        a.kimlik = o["kimlik"] as? String ?? a.kimlik
        a.simge = o["simge"] as? String ?? a.simge
        a.httpOnek = o["httpOnek"] as? [String] ?? []
        a.acikkenUstte = o["acikkenUstte"] as? Bool ?? true
        func boy(_ k: String, _ v: NSSize) -> NSSize {
            guard let x = o[k] as? [NSNumber], x.count == 2 else { return v }
            return NSSize(width: CGFloat(x[0].doubleValue), height: CGFloat(x[1].doubleValue))
        }
        a.acik = boy("acik", a.acik); a.kapali = boy("kapali", a.kapali)
        return a
    }
}

final class Widget: NSObject, NSApplicationDelegate, WKScriptMessageHandler, WKNavigationDelegate, WKUIDelegate {
    let webDir = Bundle.main.resourceURL!.appendingPathComponent("web", isDirectory: true)
    lazy var ayr = Ayar.oku(webDir.appendingPathComponent("uygulama.json"))
    var etiket: String { ayr.kimlik }
    let ayar = UserDefaults.standard

    var window: WidgetWindow!
    var web: WidgetWebView!
    var durum: NSStatusItem!
    var girisItem: NSMenuItem!
    var sag: CGFloat = 0, ust: CGFloat = 0     // sag ust kose (ekran koordinati, y yukari)
    var boyut = NSSize(width: 60, height: 60)
    var surukBasi = NSPoint.zero
    var acik = false

    // MARK: acilis
    func applicationDidFinishLaunching(_ notification: Notification) {
        menuKur()
        konumOku()
        let z0 = olcek()
        boyut = NSSize(width: (ayr.kapali.width * z0).rounded(), height: (ayr.kapali.height * z0).rounded())

        let ucc = WKUserContentController()
        ucc.add(self, name: "widget")
        ucc.addUserScript(WKUserScript(source: "window.__platform='darwin';" + olcekJS(olcek(), ayr.kapali),
                                       injectionTime: .atDocumentStart, forMainFrameOnly: true))
        let cfg = WKWebViewConfiguration()
        cfg.userContentController = ucc

        window = WidgetWindow(contentRect: cerceve(), styleMask: [.borderless], backing: .buffered, defer: false)
        window.isOpaque = false
        window.backgroundColor = .clear
        window.hasShadow = false
        window.isReleasedWhenClosed = false
        window.collectionBehavior = [.canJoinAllSpaces, .stationary, .ignoresCycle]
        seviye()

        web = WidgetWebView(frame: NSRect(origin: .zero, size: boyut), configuration: cfg)
        web.setValue(false, forKey: "drawsBackground")
        web.autoresizingMask = [.width, .height]
        web.navigationDelegate = self
        web.uiDelegate = self
        window.contentView = web

        web.loadFileURL(webDir.appendingPathComponent("index.html"), allowingReadAccessTo: webDir)
        window.orderFrontRegardless()

        NotificationCenter.default.addObserver(self, selector: #selector(ekranDegisti),
                                               name: NSApplication.didChangeScreenParametersNotification, object: nil)
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { false }

    // MARK: konum
    func varsayilanKose() -> (CGFloat, CGFloat) {
        let vf = (NSScreen.main ?? NSScreen.screens[0]).visibleFrame
        return (vf.maxX - 24, vf.maxY - 24)
    }

    func konumOku() {
        if ayar.object(forKey: "sag") != nil {
            sag = CGFloat(ayar.double(forKey: "sag")); ust = CGFloat(ayar.double(forKey: "ust"))
            let nokta = NSPoint(x: sag - 40, y: ust - 40)
            if NSScreen.screens.contains(where: { $0.visibleFrame.insetBy(dx: -10, dy: -10).contains(nokta) }) { return }
        }
        (sag, ust) = varsayilanKose()
    }

    func konumYaz() {
        let f = window.frame
        sag = f.maxX; ust = f.maxY
        ayar.set(Double(sag), forKey: "sag"); ayar.set(Double(ust), forKey: "ust")
    }

    // Olcek: Mehlika'nin Windows masaustunde (1920x1080) widget'lar ekranin belli bir oranini kapliyor
    // (ornegin Takvim 400x711 px). Tasarim boyutlari (uygulama.json) bu ekranla ayni orana gelecek sekilde olceklenir.
    func olcek() -> CGFloat {
        let elle = ayar.double(forKey: "olcek")   // istersen: defaults write <kimlik> olcek 0.9
        if elle > 0.3 && elle < 2 { return CGFloat(elle) }
        let f = (window?.screen ?? NSScreen.main ?? NSScreen.screens[0]).frame
        return max(0.45, min(1.3, min(f.width / 2115, f.height / 1155)))
    }

    // Widget tasarim boyutunda cizilir, CSS transform ile bu olcege kucultulur (yazilar orantili kalir).
    func olcekJS(_ z: CGFloat, _ tasarim: NSSize) -> String {
        "try{var s=document.documentElement.style;s.setProperty('--z','\(Double(z))');s.setProperty('--ww','\(Double(tasarim.width))px');s.setProperty('--hh','\(Double(tasarim.height))px')}catch(e){}"
    }

    func olcegiGonder(_ z: CGFloat, _ tasarim: NSSize) {
        web.evaluateJavaScript(olcekJS(z, tasarim), completionHandler: nil)
    }

    func cerceve() -> NSRect {
        NSRect(x: sag - boyut.width, y: ust - boyut.height, width: boyut.width, height: boyut.height)
    }

    @objc func ekranDegisti() { konumOku(); window.setFrame(cerceve(), display: true) }

    // Kapaliyken masaustunde, pencerelerin arkasinda durur; acilinca one gelir.
    func seviye() {
        if acik && ayr.acikkenUstte {
            window.level = .floating
        } else {
            window.level = NSWindow.Level(rawValue: Int(CGWindowLevelForKey(.desktopIconWindow)) + 1)
        }
    }

    // MARK: menu cubugu ve Duzen menusu (Cmd+C / Cmd+V icin gerekli)
    func menuKur() {
        let ana = NSMenu()
        let uygItem = NSMenuItem(); ana.addItem(uygItem)
        let uyg = NSMenu(); uygItem.submenu = uyg
        uyg.addItem(withTitle: "\(ayr.ad) kapat", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q")
        let duzItem = NSMenuItem(); ana.addItem(duzItem)
        let duz = NSMenu(title: "Düzen"); duzItem.submenu = duz
        duz.addItem(withTitle: "Geri al", action: Selector(("undo:")), keyEquivalent: "z")
        duz.addItem(withTitle: "Kes", action: #selector(NSText.cut(_:)), keyEquivalent: "x")
        duz.addItem(withTitle: "Kopyala", action: #selector(NSText.copy(_:)), keyEquivalent: "c")
        duz.addItem(withTitle: "Yapıştır", action: #selector(NSText.paste(_:)), keyEquivalent: "v")
        duz.addItem(withTitle: "Tümünü seç", action: #selector(NSText.selectAll(_:)), keyEquivalent: "a")
        NSApp.mainMenu = ana

        durum = NSStatusBar.system.statusItem(withLength: NSStatusItem.variableLength)
        durum.button?.title = ayr.simge
        let m = NSMenu()
        m.addItem(withTitle: "Aç / küçült", action: #selector(acKapa), keyEquivalent: "").target = self
        m.addItem(withTitle: "Sağ üst köşeye al", action: #selector(koseyeAl), keyEquivalent: "").target = self
        girisItem = m.addItem(withTitle: "Bilgisayar açılınca başlasın", action: #selector(girisDegistir), keyEquivalent: "")
        girisItem.target = self
        girisItem.state = FileManager.default.fileExists(atPath: ajanYolu.path) ? .on : .off
        m.addItem(.separator())
        m.addItem(withTitle: "Kapat", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "")
        durum.menu = m
    }

    @objc func acKapa() {
        web.evaluateJavaScript("window.__acKapa&&window.__acKapa()", completionHandler: nil)
    }

    @objc func koseyeAl() {
        (sag, ust) = varsayilanKose()
        window.setFrame(cerceve(), display: true)
        konumYaz()
    }

    // Girista baslatma: ~/Library/LaunchAgents icine kucuk bir plist
    var ajanYolu: URL {
        FileManager.default.homeDirectoryForCurrentUser
            .appendingPathComponent("Library/LaunchAgents/\(etiket).plist")
    }

    @objc func girisDegistir() {
        let fm = FileManager.default
        if fm.fileExists(atPath: ajanYolu.path) {
            try? fm.removeItem(at: ajanYolu)
        } else {
            let plist: [String: Any] = [
                "Label": etiket,
                "ProgramArguments": ["/usr/bin/open", "-a", Bundle.main.bundlePath],
                "RunAtLoad": true,
            ]
            try? fm.createDirectory(at: ajanYolu.deletingLastPathComponent(), withIntermediateDirectories: true)
            if let d = try? PropertyListSerialization.data(fromPropertyList: plist, format: .xml, options: 0) {
                try? d.write(to: ajanYolu)
            }
        }
        girisItem.state = fm.fileExists(atPath: ajanYolu.path) ? .on : .off
    }

    // MARK: web tarafindan gelen istekler
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
        guard let s = message.body as? String, let d = s.data(using: .utf8),
              let o = (try? JSONSerialization.jsonObject(with: d)) as? [String: Any] else { return }
        let id = (o["id"] as? NSNumber)?.intValue ?? 0
        let cmd = o["cmd"] as? String ?? ""
        let arg = o["arg"]

        switch cmd {
        case "http":
            guard let u = arg as? String, ayr.httpOnek.contains(where: { u.hasPrefix($0) }), let url = URL(string: u) else { cevap(id, false, "izin yok"); return }
            var r = URLRequest(url: url); r.timeoutInterval = 25
            URLSession.shared.dataTask(with: r) { data, _, err in
                let metin = data.map { String(decoding: $0, as: UTF8.self) }
                DispatchQueue.main.async {
                    if let metin = metin, err == nil { self.cevap(id, true, metin) } else { self.cevap(id, false, err?.localizedDescription ?? "ag") }
                }
            }.resume()
        case "open":
            if let u = arg as? String, let url = URL(string: u), ["http", "https"].contains(url.scheme ?? "") { NSWorkspace.shared.open(url) }
            cevap(id, true, "")
        case "copy":
            NSPasteboard.general.clearContents()
            NSPasteboard.general.setString(arg as? String ?? "", forType: .string)
            cevap(id, true, "")
        case "notify":
            bildir(String((arg as? String ?? "").prefix(300)))
            cevap(id, true, "")
        case "place":
            let a = arg as? [String: Any] ?? [:]
            // Web tarafi tasarim boyutunu (px) ister; pencere ekrana gore olceklenir ve ekrana sigdirilir
            acik = a["acik"] as? Bool ?? true
            var t = NSSize(width: CGFloat((a["width"] as? NSNumber)?.doubleValue ?? Double(ayr.acik.width)),
                           height: CGFloat((a["height"] as? NSNumber)?.doubleValue ?? Double(ayr.acik.height)))
            let vf = (window.screen ?? NSScreen.main ?? NSScreen.screens[0]).visibleFrame
            if ust > vf.maxY { ust = vf.maxY }
            let z = olcek()
            let bos = (ust - vf.minY - 8) / z
            if t.height > bos { t.height = max(bos, 300) }
            boyut = NSSize(width: (t.width * z).rounded(), height: (t.height * z).rounded())
            olcegiGonder(z, t)
            seviye()
            window.setFrame(cerceve(), display: true, animate: false)
            if acik { NSApp.activate(ignoringOtherApps: true); window.makeKeyAndOrderFront(nil) }
            cevap(id, true, "")
        case "drag":
            let a = arg as? [String: Any] ?? [:]
            switch a["phase"] as? String ?? "" {
            case "start": surukBasi = window.frame.origin
            case "move":
                let dx = CGFloat((a["dx"] as? NSNumber)?.doubleValue ?? 0)
                let dy = CGFloat((a["dy"] as? NSNumber)?.doubleValue ?? 0)
                window.setFrameOrigin(NSPoint(x: surukBasi.x + dx, y: surukBasi.y - dy))
            case "end": konumYaz()
            default: break
            }
        case "quit":
            NSApp.terminate(nil)
        default:
            cevap(id, false, "bilinmeyen")
        }
    }

    func cevap(_ id: Int, _ ok: Bool, _ deger: String) {
        guard id > 0, let d = try? JSONSerialization.data(withJSONObject: [deger]),
              let dizi = String(data: d, encoding: .utf8) else { return }
        web.evaluateJavaScript("window.__cevap(\(id),\(ok),\(dizi)[0])", completionHandler: nil)
    }

    func bildir(_ govde: String) {
        // Imzasiz uygulamada da calisan en basit yol: AppleScript bildirimi
        let p = Process()
        p.executableURL = URL(fileURLWithPath: "/usr/bin/osascript")
        p.arguments = ["-e", "on run argv", "-e", "display notification (item 1 of argv) with title (item 2 of argv)", "-e", "end run", govde, ayr.ad]
        try? p.run()
    }

    // MARK: disari giden baglantilar varsayilan tarayicida
    func webView(_ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction,
                 decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let u = navigationAction.request.url else { decisionHandler(.cancel); return }
        if u.isFileURL || u.scheme == "about" { decisionHandler(.allow); return }
        if ["http", "https"].contains(u.scheme ?? "") { NSWorkspace.shared.open(u) }
        decisionHandler(.cancel)
    }

    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration,
                 for navigationAction: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        if let u = navigationAction.request.url, ["http", "https"].contains(u.scheme ?? "") { NSWorkspace.shared.open(u) }
        return nil
    }
}

let uygulama = NSApplication.shared
let widget = Widget()
uygulama.delegate = widget
uygulama.setActivationPolicy(.accessory)   // Dock'ta simge yok; menu cubugunda simgesi
uygulama.run()
