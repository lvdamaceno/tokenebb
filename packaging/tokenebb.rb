# Modelo da fórmula. Vai para o repositório lvdamaceno/homebrew-tap como
# Formula/tokenebb.rb, com o sha256 do pacote da versão publicada.
class Tokenebb < Formula
  desc "Claude Code and Codex usage limits in one place"
  homepage "https://lvdamaceno.github.io/tokenebb/"
  url "https://github.com/lvdamaceno/tokenebb/archive/refs/tags/v0.1.1.tar.gz"
  sha256 "SHA256_DA_VERSAO"
  license "MIT"

  depends_on "python@3.13"

  def install
    libexec.install Dir["*.py"], "painel.html", "menubar", "skill"
    (bin/"tokenebb").write <<~SH
      #!/bin/sh
      exec "#{Formula["python@3.13"].opt_bin}/python3.13" "#{libexec}/tokenebb.py" "$@"
    SH
  end

  def caveats
    <<~TEXT
      Finish the setup:     tokenebb install
      Before uninstalling:  tokenebb uninstall
    TEXT
  end

  test do
    assert_match "tokenebb", shell_output("#{bin}/tokenebb help 2>&1", 1)
  end
end
