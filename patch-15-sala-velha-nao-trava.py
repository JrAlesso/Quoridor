#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 15 — Sala velha abandonada nao trava mais a criacao
Quoridor Online — script.js

Requer: patch-01 a patch-14 ja aplicados, nesta ordem.

SINTOMA:
  A conta de teste (manu) nao consegue criar nenhuma sala,
  mesmo depois de apagar todas as sessions no Firebase.
  Aparece "Você já tem uma sala aberta."

CAUSA (confirmada):
  Sessions e salas sao colecoes diferentes no Firebase.
  Apagar sessions so desloga, nao apaga salas. A sala antiga
  da manu continuava na colecao `salas` com status
  'esperando' ou 'em_andamento', e o patch-13 bloqueia a
  criacao quando encontra uma sala aberta com jogador1 = eu.
  Salas criadas antes do patch-13/14 (sem heartbeat na espera
  e sem finalizar ao sair) ficam orfas para sempre, e nao ha
  botao no jogo para apaga-las.

CORRECAO (1 trecho, na checagem do botao "Criar Sala"):
  Ao checar se ja tenho uma sala aberta, o jogo agora olha
  se a sala esta VIVA ou ABANDONADA:
  - viva: meu lastSeen1 e de menos de 5 minutos atras, ou,
    numa partida em andamento, o lastSeen2 do oponente e
    de menos de 30 segundos atras. Sala viva continua
    bloqueando, como no patch-13.
  - abandonada: meu lastSeen1 e de mais de 5 minutos atras
    (ou nao existe, sala antiga sem heartbeat) e o oponente
    tambem nao esta ativo. A sala e APAGADA na hora e NAO
    bloqueia mais: o jogo cria a sala nova normalmente.

  Ou seja: a manu, cuja sala velha esta parada ha horas,
  vai conseguir criar de novo na proxima tentativa, sem
  precisar apagar nada no Firebase. Salas de quem esta
  jogando agora continuam protegidas.

  Nao muda: o bloqueio de uma sala por jogador (patch-13),
  a vitoria ao sair (patch-14), nem entrar na propria sala
  (patch-11).

USO (no Termux, na pasta do jogo, depois do patch-14):
  python3 patch-15-sala-velha-nao-trava.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se o trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

OLD = """        db.collection('salas').where('jogador1', '==', currentUser).get().then(function(_snap) {
          var _jaTem = false;
          _snap.forEach(function(_d) { var _st = _d.data().status; if (_st === 'esperando' || _st === 'em_andamento') _jaTem = true; });"""

NEW = """        db.collection('salas').where('jogador1', '==', currentUser).get().then(function(_snap) {
          var _jaTem = false;
          // SALA VELHA ABANDONADA: se meu ultimo sinal e de mais de
          // 5 minutos atras (ou nao existe, sala antiga sem heartbeat)
          // e o oponente tambem nao esta ativo, a sala e apagada e
          // nao bloqueia mais. Sala de quem esta jogando agora
          // continua bloqueando, como no patch-13.
          _snap.forEach(function(_d) {
            var _data = _d.data();
            var _st = _data.status;
            if (_st !== 'esperando' && _st !== 'em_andamento') return;
            var _ls1 = _data.lastSeen1 || 0;
            var _ls2 = _data.lastSeen2 || 0;
            var _vivo = (Date.now() - _ls1 < 300000) || (_st === 'em_andamento' && (Date.now() - _ls2 < 30000));
            if (_vivo) { _jaTem = true; }
            else { db.collection('salas').doc(_d.id).delete().catch(function(){}); }
          });"""

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-15-sala-velha-nao-trava.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    count = text.count(OLD)
    print(f"checagem de sala aberta: encontrado {count}x (esperado: 1x)")
    if count != 1:
        print("ABORTADO. Nada foi alterado.")
        print("Confira se o patch-01 a patch-14 ja foram aplicados, nesta ordem.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD, NEW, 1)
    print("Aplicado: sala velha abandonada nao trava mais a criacao")

    target.write_text(text, encoding="utf-8")
    print("Patch-15 aplicado.")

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

    print("Pronto. Teste: na conta da manu, tente criar uma sala.")
    print("A sala velha abandonada tem que ser apagada sozinha")
    print("e a sala nova tem que ser criada normal.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
