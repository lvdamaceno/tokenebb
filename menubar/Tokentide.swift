// Tokentide na barra de menu do macOS. Lê o mesmo servidor local do painel.
import AppKit
import UserNotifications

let painel = "http://127.0.0.1:8765"

struct Janela: Decodable { let usado: Double; let renova: Double; let renovada: Bool; let acaba: Double? }
struct Conta: Decodable { let id: String; let nome: String; let janelas: [String: Janela]; let linhas: [String]? }
struct Aviso: Decodable { let titulo: String; let texto: String }
struct Entrega: Decodable { let avisos: [Aviso] }
struct Dados: Decodable { let idioma: String; let contas: [Conta]; let sugestao: String; let melhor: String? }

var ingles = false  // segue o idioma escolhido no painel
func tr(_ pt: String, _ en: String) -> String { ingles ? en : pt }

func livre(_ j: Janela) -> Int { j.renovada ? 100 : max(0, 100 - Int(j.usado.rounded())) }

func duracao(_ segundos: Double) -> String {
    let s = max(0, Int(segundos))
    let (d, h, m) = (s / 86400, s % 86400 / 3600, s % 3600 / 60)
    if d > 0 { return "\(d)d \(h)h" }
    return h > 0 ? "\(h)h \(m)min" : "\(m)min"
}

/// Texto curto da barra: a folga da janela mais apertada de cada conta com dados.
func resumo(_ dados: Dados) -> String {
    let comDados = dados.contas.filter { !$0.janelas.isEmpty }
    let variosClaude = comDados.filter { $0.id.hasPrefix("claude-") }.count > 1
    return comDados.map { c in
        let nome = c.id == "codex" ? "GPT" : !c.id.hasPrefix("claude-") ? c.nome
            : variosClaude ? c.id.replacingOccurrences(of: "claude-", with: "") : "Claude"
        return "\(nome) \(c.janelas.values.map(livre).min() ?? 0)%"
    }.joined(separator: " · ")
}

func linhas(_ conta: Conta) -> [String] {
    if conta.janelas.isEmpty { return conta.linhas ?? [tr("sem dados ainda", "no data yet")] }
    return ["5h", "semana"].compactMap { nome in
        guard let j = conta.janelas[nome] else { return nil }
        let quando = j.renovada ? tr("renovada", "reset")
            : tr("renova em ", "resets in ") + duracao(j.renova - Date().timeIntervalSince1970)
        let rotulo = nome == "5h" ? tr("5 horas", "5 hours") : tr("Semana", "Week")
        let fim = j.acaba.map { " · " + tr("acaba em ", "runs out in ") + duracao($0 - Date().timeIntervalSince1970) } ?? ""
        return "\(rotulo): \(livre(j))% \(tr("livre", "free")) · \(quando)\(fim)"
    }
}

func buscar(_ pronto: @escaping (Dados?) -> Void) {
    var pedido = URLRequest(url: URL(string: painel + "/api")!)
    pedido.cachePolicy = .reloadIgnoringLocalCacheData
    pedido.timeoutInterval = 10
    URLSession.shared.dataTask(with: pedido) { corpo, _, _ in
        let dados = corpo.flatMap { try? JSONDecoder().decode(Dados.self, from: $0) }
        if let d = dados { ingles = d.idioma == "en" }
        pronto(dados)
    }.resume()
}

/// Avisos pendentes; o cabeçalho diz ao serviço se este app pode mostrá-los.
func buscarAvisos(autorizado: Bool, _ pronto: @escaping ([Aviso]) -> Void) {
    var pedido = URLRequest(url: URL(string: painel + "/api/menu")!)
    pedido.cachePolicy = .reloadIgnoringLocalCacheData
    pedido.timeoutInterval = 10
    pedido.setValue(autorizado ? "1" : "0", forHTTPHeaderField: "X-Tokentide-Menu")
    URLSession.shared.dataTask(with: pedido) { corpo, _, _ in
        pronto(corpo.flatMap { try? JSONDecoder().decode(Entrega.self, from: $0) }?.avisos ?? [])
    }.resume()
}

/// O logotipo em traço único: aro com o nível de água. O macOS pinta conforme o tema.
func iconeDaBarra() -> NSImage {
    let imagem = NSImage(size: NSSize(width: 18, height: 18), flipped: true) { _ in
        let aro = NSBezierPath(ovalIn: NSRect(x: 2, y: 2, width: 14, height: 14))
        NSGraphicsContext.saveGraphicsState()
        aro.addClip()
        let onda = NSBezierPath()
        onda.move(to: NSPoint(x: 1, y: 10))
        onda.curve(to: NSPoint(x: 9, y: 10), controlPoint1: NSPoint(x: 3.7, y: 7.6), controlPoint2: NSPoint(x: 6.3, y: 7.6))
        onda.curve(to: NSPoint(x: 17, y: 10), controlPoint1: NSPoint(x: 11.7, y: 12.4), controlPoint2: NSPoint(x: 14.3, y: 12.4))
        onda.line(to: NSPoint(x: 17, y: 18)); onda.line(to: NSPoint(x: 1, y: 18)); onda.close()
        NSColor.black.setFill(); onda.fill()
        NSGraphicsContext.restoreGraphicsState()
        aro.lineWidth = 1.5; NSColor.black.setStroke(); aro.stroke()
        return true
    }
    imagem.isTemplate = true
    imagem.accessibilityDescription = "Tokentide"
    return imagem
}

// Ícones que o usuário pode escolher para cada conta (SF Symbols).
let simbolos: [(String, String, String)] = [
    ("sparkle", "Brilho", "Sparkle"), ("hexagon.fill", "Hexágono", "Hexagon"),
    ("briefcase.fill", "Maleta", "Briefcase"), ("person.fill", "Pessoa", "Person"),
    ("house.fill", "Casa", "Home"), ("star.fill", "Estrela", "Star"),
    ("bolt.fill", "Raio", "Bolt"), ("terminal.fill", "Terminal", "Terminal"),
    ("leaf.fill", "Folha", "Leaf"), ("cube.fill", "Cubo", "Cube")]

func simboloDe(_ conta: Conta, entre contas: [Conta]) -> String {
    if let escolhido = UserDefaults.standard.string(forKey: "icone." + conta.id) { return escolhido }
    if conta.id == "codex" { return "hexagon.fill" }
    let padrao = ["sparkle", "briefcase.fill", "person.fill", "house.fill", "star.fill"]
    let posicao = contas.filter { $0.id != "codex" }.firstIndex { $0.id == conta.id } ?? 0
    return padrao[posicao % padrao.count]
}

func imagemDoSimbolo(_ nome: String) -> NSImage? {
    NSImage(systemSymbolName: nome, accessibilityDescription: nil)?
        .withSymbolConfiguration(NSImage.SymbolConfiguration(pointSize: 12, weight: .semibold))
}

/// Logo e, por conta, "ícone folga%", numa imagem só que o macOS pinta conforme o tema.
func imagemDaBarra(_ dados: Dados) -> NSImage {
    let fonte: [NSAttributedString.Key: Any] = [
        .font: NSFont.monospacedDigitSystemFont(ofSize: 12.5, weight: .medium), .foregroundColor: NSColor.black]
    let partes: [(NSImage?, NSString)] = dados.contas.filter { !$0.janelas.isEmpty }.map { c in
        (imagemDoSimbolo(simboloDe(c, entre: dados.contas)), "\(c.janelas.values.map(livre).min() ?? 0)%" as NSString)
    }
    let logo = iconeDaBarra()
    let largura = partes.reduce(logo.size.width) { total, p in
        total + 8 + (p.0?.size.width ?? 0) + 3 + ceil(p.1.size(withAttributes: fonte).width)
    }
    let imagem = NSImage(size: NSSize(width: largura, height: 18), flipped: false) { _ in
        logo.draw(in: NSRect(x: 0, y: 0, width: logo.size.width, height: 18))
        var x = logo.size.width
        for (icone, texto) in partes {
            x += 8
            if let i = icone {
                i.draw(in: NSRect(x: x, y: (18 - i.size.height) / 2, width: i.size.width, height: i.size.height))
                x += i.size.width
            }
            x += 3
            let tamanho = texto.size(withAttributes: fonte)
            texto.draw(at: NSPoint(x: x, y: (18 - tamanho.height) / 2), withAttributes: fonte)
            x += ceil(tamanho.width)
        }
        return true
    }
    imagem.isTemplate = true
    imagem.accessibilityDescription = "Tokentide " + resumo(dados)
    return imagem
}

/// "icones" (padrão), "nomes" ou "logo".
func estiloDaBarra() -> String { UserDefaults.standard.string(forKey: "estilo") ?? "icones" }

final class App: NSObject, NSApplicationDelegate, NSMenuDelegate, UNUserNotificationCenterDelegate {
    let item = NSStatusBar.system.statusItem(withLength: NSStatusItem.variableLength)
    let menu = NSMenu()
    var dados: Dados?

    func applicationDidFinishLaunching(_ notification: Notification) {
        item.button?.image = iconeDaBarra()
        item.button?.imagePosition = .imageLeading
        menu.delegate = self
        item.menu = menu
        let central = UNUserNotificationCenter.current()
        central.delegate = self
        central.requestAuthorization(options: [.alert, .sound]) { _, erro in
            if let erro = erro { NSLog("Tokentide: notificações indisponíveis: %@", erro.localizedDescription) }
            DispatchQueue.main.async { self.atualizar() }
        }
        atualizar()
        let timer = Timer(timeInterval: 30, repeats: true) { _ in self.atualizar() }
        RunLoop.main.add(timer, forMode: .common)
        let avisos = Timer(timeInterval: 3, repeats: true) { _ in self.conferirAvisos() }
        RunLoop.main.add(avisos, forMode: .common)
    }

    func atualizar() {
        buscar { novos in
            DispatchQueue.main.async {
                self.dados = novos
                self.pintarBarra()
                self.montar()
            }
        }
    }

    func pintarBarra() {
        guard let botao = item.button else { return }
        let estilo = estiloDaBarra()
        botao.toolTip = dados.map(resumo)
        if let d = dados, estilo == "icones" {
            botao.image = imagemDaBarra(d)
            botao.title = ""
        } else {
            botao.image = iconeDaBarra()
            botao.title = dados.map { estilo == "nomes" ? " " + resumo($0) : "" } ?? " –"
        }
    }

    func opcao(_ titulo: String, _ seletor: Selector, _ valor: [String], marcado: Bool, imagem: NSImage? = nil) -> NSMenuItem {
        let linha = NSMenuItem(title: titulo, action: seletor, keyEquivalent: "")
        linha.target = self
        linha.representedObject = valor
        linha.state = marcado ? .on : .off
        linha.image = imagem
        return linha
    }

    /// Submenus "Aparência da barra" e um por conta para escolher o ícone.
    func preferencias(_ dados: Dados) {
        let aparencia = NSMenu()
        for (valor, pt, en) in [("icones", "Ícones e números", "Icons and numbers"),
                                ("nomes", "Nomes e números", "Names and numbers"),
                                ("logo", "Só o logo", "Logo only")] {
            aparencia.addItem(opcao(tr(pt, en), #selector(mudarEstilo(_:)), [valor], marcado: estiloDaBarra() == valor))
        }
        aparencia.addItem(.separator())
        for conta in dados.contas {
            let escolha = NSMenu()
            let atual = simboloDe(conta, entre: dados.contas)
            for (simbolo, pt, en) in simbolos {
                escolha.addItem(opcao(tr(pt, en), #selector(mudarIcone(_:)), [conta.id, simbolo],
                                      marcado: simbolo == atual, imagem: imagemDoSimbolo(simbolo)))
            }
            let linha = NSMenuItem(title: tr("Ícone de ", "Icon for ") + conta.nome, action: nil, keyEquivalent: "")
            linha.image = imagemDoSimbolo(atual)
            linha.submenu = escolha
            aparencia.addItem(linha)
        }
        let linha = NSMenuItem(title: tr("Aparência da barra", "Menu bar appearance"), action: nil, keyEquivalent: "")
        linha.submenu = aparencia
        menu.addItem(linha)
    }

    @objc func mudarEstilo(_ linha: NSMenuItem) {
        guard let v = linha.representedObject as? [String] else { return }
        UserDefaults.standard.set(v[0], forKey: "estilo")
        pintarBarra()
    }

    @objc func mudarIcone(_ linha: NSMenuItem) {
        guard let v = linha.representedObject as? [String] else { return }
        UserDefaults.standard.set(v[1], forKey: "icone." + v[0])
        pintarBarra()
    }

    func conferirAvisos() {
        UNUserNotificationCenter.current().getNotificationSettings { ajustes in
            buscarAvisos(autorizado: ajustes.authorizationStatus == .authorized) { $0.forEach(self.notificar) }
        }
    }

    func notificar(_ aviso: Aviso) {
        let conteudo = UNMutableNotificationContent()
        conteudo.title = aviso.titulo
        conteudo.body = aviso.texto
        conteudo.sound = .default
        UNUserNotificationCenter.current().add(
            UNNotificationRequest(identifier: UUID().uuidString, content: conteudo, trigger: nil))
    }

    func userNotificationCenter(_ center: UNUserNotificationCenter, willPresent notification: UNNotification,
                                withCompletionHandler pronto: @escaping (UNNotificationPresentationOptions) -> Void) {
        pronto([.banner, .sound])
    }

    func userNotificationCenter(_ center: UNUserNotificationCenter, didReceive response: UNNotificationResponse,
                                withCompletionHandler pronto: @escaping () -> Void) {
        DispatchQueue.main.async { self.abrir() }
        pronto()
    }

    func menuNeedsUpdate(_ menu: NSMenu) {
        montar()  // recalcula as contagens na hora de abrir
        atualizar()
    }

    func texto(_ titulo: String, negrito: Bool = false, recuo: Int = 0) {
        let linha = NSMenuItem(title: titulo, action: #selector(abrir), keyEquivalent: "")
        linha.target = self
        linha.indentationLevel = recuo
        if negrito {
            linha.attributedTitle = NSAttributedString(
                string: titulo, attributes: [.font: NSFont.boldSystemFont(ofSize: NSFont.systemFontSize)])
        }
        menu.addItem(linha)
    }

    func acao(_ titulo: String, _ seletor: Selector, _ tecla: String) {
        let linha = NSMenuItem(title: titulo, action: seletor, keyEquivalent: tecla)
        linha.target = self
        menu.addItem(linha)
    }

    func montar() {
        menu.removeAllItems()
        if let dados = dados {
            texto(dados.sugestao)
            for conta in dados.contas {
                menu.addItem(.separator())
                texto(conta.nome + (conta.id == dados.melhor ? "  ★" : ""), negrito: true)
                menu.items.last?.image = imagemDoSimbolo(simboloDe(conta, entre: dados.contas))
                linhas(conta).forEach { texto($0, recuo: 1) }
            }
        } else {
            texto(tr("O serviço do Tokentide não está respondendo", "The Tokentide service is not responding"))
        }
        menu.addItem(.separator())
        if let d = dados { preferencias(d) }
        acao(tr("Abrir painel", "Open dashboard"), #selector(abrir), "o")
        acao(tr("Sair", "Quit"), #selector(sair), "q")
    }

    @objc func abrir() { NSWorkspace.shared.open(URL(string: painel)!) }
    @objc func sair() { NSApp.terminate(nil) }
}

if CommandLine.arguments.contains("--print") {  // para conferir sem a interface
    let fim = DispatchSemaphore(value: 0)
    buscar { dados in
        if let d = dados {
            print(resumo(d))
            d.contas.forEach { print($0.nome); linhas($0).forEach { print("  " + $0) } }
        } else { print("sem resposta") }
        fim.signal()
    }
    fim.wait()
} else if let n = CommandLine.arguments.firstIndex(of: "--preview"), n + 1 < CommandLine.arguments.count {
    let fim = DispatchSemaphore(value: 0)
    var recebidos: Dados?
    buscar { recebidos = $0; fim.signal() }
    fim.wait()
    if let d = recebidos, let tiff = imagemDaBarra(d).tiffRepresentation,
       let png = NSBitmapImageRep(data: tiff)?.representation(using: .png, properties: [:]) {
        try? png.write(to: URL(fileURLWithPath: CommandLine.arguments[n + 1]))
        print(imagemDaBarra(d).size.width)
    }
} else {
    let app = NSApplication.shared
    let delegate = App()
    app.delegate = delegate
    app.setActivationPolicy(.accessory)
    app.run()
}
