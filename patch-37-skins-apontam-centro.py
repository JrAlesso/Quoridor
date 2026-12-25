#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 37 — todas as skins apontam para o
meio do tabuleiro (ninguem ve de cabeca para baixo)
Quoridor Online — script.js

Requer: patch-01 a patch-35 ja aplicados.
SUBSTITUI o patch-36: este patch ja inclui a correcao
do patch-36 (bandeira/emoji). NAO precisa aplicar o
patch-36 antes — se ele ja estiver aplicado, estes
pontos sao detectados e pulados.

DEFEITO (visto por Alessandro, 09/12/2026, com foto):
  No online, quem ENTRA na sala (convidado, jogador 2)
  ve a skin de cabeca para baixo na tela dele. Na foto,
  o Dragao Ancestral estava com a cabeca e o efeito
  vermelho (chamas) para baixo. Quando ele e o criador
  da sala, ve normal.
  Regra pedida por ele: os DOIS jogadores veem normal,
  com a skin apontada para o MEIO do tabuleiro, e isso
  vale para TODAS as skins.

O QUE FOI DESCOBERTO (no codigo, sem mexer em nada):
  No online, o tabuleiro de quem entrou e girado 180
  graus por CSS (draw(): canvas rotate(180deg) quando
  meuIndice === 1). O NUMERO do peao gira de volta
  (rotateText) e fica direito — mas o DESENHO da skin
  nao girava de volta. Por isso, na tela de quem
  entrou, tudo que tem "cima e baixo" ficava invertido:
  - o emoji da skin (drawFlagPawn) e a bandeira real
    (drawFlagPawnReal) — era o patch-36;
  - o Dragao Ancestral: as chamas do efeito 'dragon'
    sobem para cima do peao e a cabeca/asas/chifres da
    forma 'dragon' ficam em cima — os dois de cabeca
    para baixo na tela de quem entrou;
  - as chamas do efeito 'fire' (e familia: inferno,
    lava, vulcao, meteoro, thunderstorm, skull) e a
    coroa do efeito 'crown'/'rei', que tambem ficam em
    cima do peao.
  Os outros efeitos sao circulares (giram em volta do
  peao) e as formas base (circulo, quadrado, losango,
  hexagono, estrela) sao simetricas em 180 graus — nao
  mudam nada com o giro e nao sao tocadas.
  O patch-36, sozinho, NAO arrumava o dragao, porque o
  dragao e desenhado em outro lugar do codigo (o
  drawPawn base) e nao no desenho de bandeira/emoji.

CORRECAO (o mesmo truque do numero, so no defeito):
  Quando o tabuleiro esta girado (rotateText), gira o
  desenho da skin 180 graus em volta do centro do peao
  antes de desenhar — ai na tela de quem entrou ela
  volta a ficar direita, apontada para o meio. Quando
  nao esta girado (criador), nao muda nada.
  A. Emoji da skin gira de volta. (1x; pula se o 36
     ja estiver aplicado)
  B. Wrapper das bandeiras reais passa o rotateText.
     (1x; pula se o 36 ja estiver aplicado)
  C. Bandeira real gira de volta. (1x; pula se o 36
     ja estiver aplicado)
  D. Chamas do Dragao Ancestral giram de volta. (1x)
  E. Chamas do efeito fogo (e familia) giram de volta.
     (1x)
  F. Coroa gira de volta. (1x)
  G. Corpo do dragao (cabeca, asas, chifres, olhos)
     gira de volta. (1x)

  O que NAO muda: o criador da sala continua igual;
  o numero do peao continua igual; nenhum efeito
  circular e nenhuma forma base muda; nada fora do
  desenho da skin no tabuleiro.

USO (no Termux, na pasta do jogo):
  python3 patch-37-skins-apontam-centro.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado na contagem
  esperada, aborta SEM alterar nada.
  Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

ROT = "    // PATCH-37: tabuleiro girado — gira o desenho de volta\n    // para a skin ficar direita, apontada para o meio.\n    if (rotateText) { ctx.save(); ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }"
ROT_CLOSE = "    if (rotateText) { ctx.restore(); }"

# ---------- A/B/C: do patch-36 (tolerante: pula se ja aplicado) ----------
OLD_A = """function drawFlagPawn(p, x, y, rad, active, rotateText, skin) {
    var ctx = canvas.getContext('2d');
    ctx.save();
    if (active) {"""

NEW_A = """function drawFlagPawn(p, x, y, rad, active, rotateText, skin) {
    var ctx = canvas.getContext('2d');
    ctx.save();
    // PATCH-37: no online, o tabuleiro de quem entrou na sala
    // e girado 180deg — o numero gira de volta (rotateText),
    // mas o emoji nao girava e ficava de cabeca para baixo
    // na tela dele. Gira o desenho de volta aqui.
    if (rotateText) { ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }
    if (active) {"""

OLD_B = """            if (skin && skin.categoria === 'paises') {
                drawFlagPawnReal(skin, p, x, y, rad, active);
                return;
            }"""

NEW_B = """            if (skin && skin.categoria === 'paises') {
                drawFlagPawnReal(skin, p, x, y, rad, active, rotateText);
                return;
            }"""

OLD_C = """function drawFlagPawnReal(skin, p, x, y, rad, active) {
    loadFlagImage(skin, function(img) {
        var ctx = canvas.getContext('2d');
        ctx.save();
        ctx.beginPath();"""

NEW_C = """function drawFlagPawnReal(skin, p, x, y, rad, active, rotateText) {
    loadFlagImage(skin, function(img) {
        var ctx = canvas.getContext('2d');
        ctx.save();
        // PATCH-37: igual ao emoji — gira a bandeira (e o numero)
        // de volta quando o tabuleiro esta girado, senao fica de
        // cabeca para baixo na tela de quem entrou na sala.
        if (rotateText) { ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }
        ctx.beginPath();"""

# Pontos simples (troca de um trecho por outro). O terceiro
# elemento de cada tupla e o trecho que prova que o ponto
# JA foi aplicado (pelo patch-36), para pular sem erro.
SIMPLE_POINTS = [
    ("A. Emoji da skin gira de volta", OLD_A, NEW_A,
     "ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }\n    if (active) {"),
    ("B. Wrapper passa rotateText", OLD_B, NEW_B,
     "drawFlagPawnReal(skin, p, x, y, rad, active, rotateText);"),
    ("C. Bandeira real gira de volta", OLD_C, NEW_C,
     "ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }\n        ctx.beginPath();"),
]

# Pontos duplos (abre o giro no comeco do desenho e fecha
# no fim dele). Cada ponto conta 1x na abertura e 1x no
# fechamento.
DOUBLE_POINTS = [
    ("D. Chamas do Dragao Ancestral",
     "        if (skin.efeito === 'dragon') {\n          for(var i = 0; i < 18; i++) {",
     "        if (skin.efeito === 'dragon') {\n" + ROT + "\n          for(var i = 0; i < 18; i++) {",
     "          ctx.globalAlpha = 1;\n        } else if (skin.efeito === 'blackhole') {",
     "          ctx.globalAlpha = 1;\n" + ROT_CLOSE + "\n        } else if (skin.efeito === 'blackhole') {"),
    ("E. Chamas do efeito fogo (e familia)",
     "        } else if (skin.efeito === 'fire' || skin.efeito === 'thunderstorm' || skin.efeito === 'volcano' || skin.efeito === 'skull' || skin.efeito === 'inferno' || skin.efeito === 'lava' || skin.efeito === 'meteor') {\n          var flameColor1 =",
     "        } else if (skin.efeito === 'fire' || skin.efeito === 'thunderstorm' || skin.efeito === 'volcano' || skin.efeito === 'skull' || skin.efeito === 'inferno' || skin.efeito === 'lava' || skin.efeito === 'meteor') {\n" + ROT + "\n          var flameColor1 =",
     "          ctx.globalAlpha = 1;\n        } else if (skin.efeito === 'ice' || skin.efeito === 'ice_dragon') {",
     "          ctx.globalAlpha = 1;\n" + ROT_CLOSE + "\n        } else if (skin.efeito === 'ice' || skin.efeito === 'ice_dragon') {"),
    ("F. Coroa gira de volta",
     "        } else if (skin.efeito === 'crown' || skin.efeito === 'rei') {\n          ctx.fillStyle = '#ffd700';",
     "        } else if (skin.efeito === 'crown' || skin.efeito === 'rei') {\n" + ROT + "\n          ctx.fillStyle = '#ffd700';",
     "          ctx.lineTo(x + rad * 0.6, y - rad * 0.6);\n          ctx.closePath();\n          ctx.fill();\n        }",
     "          ctx.lineTo(x + rad * 0.6, y - rad * 0.6);\n          ctx.closePath();\n          ctx.fill();\n" + ROT_CLOSE + "\n        }"),
    ("G. Corpo do dragao gira de volta",
     "        if (skin.forma === 'dragon') {\n          ctx.ellipse(x, y + rad*0.1, rad*0.75, rad*0.9, 0, 0, Math.PI*2);",
     "        if (skin.forma === 'dragon') {\n" + ROT + "\n          ctx.ellipse(x, y + rad*0.1, rad*0.75, rad*0.9, 0, 0, Math.PI*2);",
     "          ctx.arc(x + rad*0.15, y - rad*0.55, rad*0.08, 0, Math.PI*2);\n          ctx.fill();\n        } else {",
     "          ctx.arc(x + rad*0.15, y - rad*0.55, rad*0.08, 0, Math.PI*2);\n          ctx.fill();\n" + ROT_CLOSE + "\n        } else {"),
]

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-37-skins-apontam-centro.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    # Verificacao (nada e alterado aqui).
    todo_simple = []
    for name, old, new, already in SIMPLE_POINTS:
        if already in text and text.count(old) == 0:
            print(f"{name}: ja estava aplicado (do patch-36), pulando.")
            continue
        c = text.count(old)
        print(f"{name}: encontrado {c}x (esperado: 1x)")
        if c != 1:
            print(f"ABORTADO em '{name}'. Nada foi alterado.")
            return 2
        todo_simple.append((name, old, new))

    todo_double = []
    for name, o_old, o_new, c_old, c_new in DOUBLE_POINTS:
        co = text.count(o_old)
        cc = text.count(c_old)
        print(f"{name}: abertura {co}x, fechamento {cc}x (esperado: 1x e 1x)")
        if co != 1 or cc != 1:
            print(f"ABORTADO em '{name}'. Nada foi alterado.")
            return 2
        todo_double.append((name, o_old, o_new, c_old, c_new))

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    for name, old, new in todo_simple:
        text = text.replace(old, new, 1)
        print(f"Aplicado: {name}")
    for name, o_old, o_new, c_old, c_new in todo_double:
        text = text.replace(o_old, o_new, 1)
        text = text.replace(c_old, c_new, 1)
        print(f"Aplicado: {name}")

    target.write_text(text, encoding="utf-8")
    print("Patch-37 aplicado.")

    try:
        r = subprocess.run(["node", "--check", str(target)],
                           capture_output=True, text=True, timeout=30)
        if r.returncode == 0:
            print("node --check: OK, sintaxe valida.")
        else:
            print("node --check: FALHOU — restaurando backup.")
            print(r.stderr or r.stdout)
            shutil.copy2(backup, target)
            return 3
    except FileNotFoundError:
        print("node nao encontrado, pulei o --check. Confira no navegador.")
    except Exception as e:
        print(f"Aviso: nao consegui rodar node --check ({e}).")

    print("Pronto. Depois do deploy, teste no site:")
    print("1. Dois celulares, partida online, com a skin")
    print("   Dragao Ancestral em um deles.")
    print("2. Quem ENTROU na sala olha o dragao: cabeca e")
    print("   chamas para cima, para o meio do tabuleiro.")
    print("3. O criador olha o mesmo dragao: continua")
    print("   direito, como antes.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
