#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 19 — ELO justo no Online: simetrico e por forca do oponente
Quoridor Online — script.js

Requer: patch-01 a patch-18 ja aplicados, nesta ordem.

PROBLEMA (sistema antigo):
  Vitoria sempre +25 de ELO, derrota sempre -15, nao importava
  contra quem. Com 50% de vitorias o jogador ganhava +5 por
  partida em media, e bastava ganhar 37,5% das partidas para
  subir para sempre — o ELO media quantas partidas a pessoa
  jogou, nao o quanto ela e boa. Ganhar de um iniciante valia
  o mesmo que ganhar do melhor do ranking.

SISTEMA NOVO (so no modo Online):
  Base simetrica de 20 pontos, ajustada pela diferenca de ELO:
    ajuste = limita( arredonda((eloOponente - meuElo) / 40), -10, +10 )
    vitoria: +(20 + ajuste)   -> de +10 a +30
    derrota: -(20 - ajuste)   -> de -10 a -30
  Exemplos:
    contra alguem do mesmo ELO:  vitoria +20, derrota -20
    vitoria contra alguem 400+ de ELO acima: +30
    vitoria contra alguem 400+ de ELO abaixo: +10
    derrota para alguem 400+ de ELO acima:   -10
    derrota para alguem 400+ de ELO abaixo:  -30
  Os dois lados calculam com a mesma formula, entao o que um
  ganha o outro perde: soma zero, sem inflacao. Com 50% de
  vitorias contra iguais, o saldo e 0 — para subir e preciso
  ganhar mais do que perder, ou ganhar de gente mais forte.

  O ELO do oponente e lido do Firestore no fim da partida
  (usernames -> users, perfil sincronizado no inicio da
  partida pelo patch-16). Se a leitura falhar, usa o proprio
  ELO como fallback, ou seja, trata como empate de forca (+-20).

  XP NAO MUDA, por decisao do Alessandro: vitoria +80 de XP,
  derrota +20 de XP. Quem perde continua ganhando XP pela
  experiencia da partida, mesmo que pouco.

CORRECAO (3 pontos):
  A. O callback do fim da partida vira async, para poder
     buscar o ELO do oponente no Firestore (1x).
  B. Calculo de _pontosBase: de fixo 25/-15 para a formula
     com ajuste (1x). O card de ELO e o historico passam a
     usar o valor calculado.
  C. O card de fim de partida mostra o delta calculado, em
     vez do '+25'/'-15' fixo (1x).

USO (no Termux, na pasta do jogo, depois do patch-18):
  python3 patch-19-elo-justo-online.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

OLD_A = "      autoResetTimer = setTimeout(function() {"
NEW_A = "      autoResetTimer = setTimeout(async function() {"

OLD_B = """                var _pontosBase = _euVenci ? 25 : -15;
                var _xpGanho = _euVenci ? 80 : 20;"""

NEW_B = """                // ELO JUSTO: base simetrica de 20, ajustada pela
                // diferenca de ELO. Ganhar de gente mais forte vale
                // mais; perder para gente mais fraca tira mais.
                var _eloOponente = _meuElo;
                try {
                  var _nomeOponente = (G.p1Name === currentUser) ? G.p2Name : G.p1Name;
                  if (_nomeOponente && _nomeOponente !== 'Aguardando...' && _nomeOponente !== 'Player 2') {
                    var _nickOp = await db.collection('usernames').doc(String(_nomeOponente).toLowerCase()).get();
                    if (_nickOp.exists) {
                      var _uidOp = (_nickOp.data() || {}).uid || (_nickOp.data() || {}).userId;
                      if (_uidOp) {
                        var _docOp = await db.collection('users').doc(_uidOp).get();
                        if (_docOp.exists) _eloOponente = (((_docOp.data() || {}).stats || {}).rankPoints || 0);
                      }
                    }
                  }
                } catch (eOp) { /* sem ELO do oponente: trata como igual */ }
                var _ajuste = Math.max(-10, Math.min(10, Math.round((_eloOponente - _meuElo) / 40)));
                var _pontosBase = _euVenci ? (20 + _ajuste) : -(20 - _ajuste);
                var _xpGanho = _euVenci ? 80 : 20;"""

OLD_C = "                var _eloDelta = _euVenciCard ? '+25' : '-15';"
NEW_C = "                var _eloDelta = (_pontosBase >= 0 ? '+' : '') + _pontosBase;"

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-19-elo-justo-online.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    c_a = text.count(OLD_A)
    print(f"A. callback do fim da partida: encontrado {c_a}x (esperado: 1x)")
    if c_a != 1:
        print("ABORTADO em 'A'. Nada foi alterado.")
        return 2

    c_b = text.count(OLD_B)
    print(f"B. calculo do ELO: encontrado {c_b}x (esperado: 1x)")
    if c_b != 1:
        print("ABORTADO em 'B'. Nada foi alterado.")
        return 2

    c_c = text.count(OLD_C)
    print(f"C. card do ELO: encontrado {c_c}x (esperado: 1x)")
    if c_c != 1:
        print("ABORTADO em 'C'. Nada foi alterado.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD_A, NEW_A, 1)
    print("Aplicado: A. callback do fim da partida vira async")
    text = text.replace(OLD_B, NEW_B, 1)
    print("Aplicado: B. ELO simetrico +-20 com ajuste por diferenca")
    text = text.replace(OLD_C, NEW_C, 1)
    print("Aplicado: C. card mostra o ELO calculado")

    target.write_text(text, encoding="utf-8")
    print("Patch-19 aplicado.")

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

    print("Pronto. Teste: jogue Online contra alguem do mesmo ELO.")
    print("Vitoria tem que dar +20 e derrota -20. Contra alguem")
    print("bem mais forte, a vitoria vale ate +30; contra alguem")
    print("bem mais fraco, a derrota tira ate -30. O XP continua")
    print("igual: +80 na vitoria, +20 na derrota.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
