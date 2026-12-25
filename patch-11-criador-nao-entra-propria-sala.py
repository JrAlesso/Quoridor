#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 11 — Criador nao entra na propria sala
Quoridor Online — script.js

Requer: patch-01 a patch-10 ja aplicados, nesta ordem.

SINTOMA:
  O jogador que cria a sala consegue entrar na sala que
  ele mesmo criou e e levado para o tabuleiro, jogando
  contra ele mesmo.

CAUSA (confirmada no codigo):
  listarSalasAbertas() mostra TODAS as salas com status
  'esperando', inclusive a sala do proprio jogador.
  Ao clicar em "Entrar" (ou entrar pelo ID), entrarSala()
  checava sala finalizada, senha e jogador2 cheio, mas
  nunca checava se quem estava entrando era o jogador1.
  Como jogador2 estava vazio, ele fazia:
    jogador2 = nomeJogador (o mesmo do jogador1)
    status = 'em_andamento'
  e chamava iniciarJogoOnline(), levando o criador para
  o tabuleiro como os dois jogadores.

CORRECAO (1 trecho, em entrarSala()):
  Se data.jogador1 === nomeJogador, mostra a mensagem
  escolhida pelo Alessandro e retorna sem entrar:
    "❌ Esta sala é sua! Espere outro jogador entrar."
  Isso cobre os dois caminhos de entrada: botao "Entrar"
  da lista e entrada pelo ID da sala, pois os dois passam
  por entrarSalaComSenha() -> entrarSala().

  O jogador 2 continua podendo voltar para a propria
  partida (caso data.jogador2 === nomeJogador), como antes.
  Nao muda: criar sala, entrar em sala de outro jogador,
  senha, regras, IA, nem o modo offline / local.

USO (no Termux, na pasta do jogo, depois do patch-10):
  python3 patch-11-criador-nao-entra-propria-sala.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se o trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

OLD = """        if (data.status === 'finalizada') {
          document.getElementById('sala-status').textContent = '❌ Sala já finalizada.';
          return;
        }"""

NEW = """        if (data.status === 'finalizada') {
          document.getElementById('sala-status').textContent = '❌ Sala já finalizada.';
          return;
        }
        // CRIADOR NAO ENTRA NA PROPRIA SALA: sem isso, o criador
        // era colocado como jogador2 tambem e ia para o tabuleiro
        // jogando contra ele mesmo.
        if (data.jogador1 === nomeJogador) {
          document.getElementById('sala-status').textContent = '❌ Esta sala é sua! Espere outro jogador entrar.';
          return;
        }"""

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-11-criador-nao-entra-propria-sala.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    count = text.count(OLD)
    print(f"entrarSala checagem de sala finalizada: encontrado {count}x (esperado: 1x)")
    if count != 1:
        print("ABORTADO. Nada foi alterado.")
        print("Confira se o patch-01 a patch-10 ja foram aplicados, nesta ordem.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD, NEW, 1)
    print("Aplicado: criador nao entra na propria sala")

    target.write_text(text, encoding="utf-8")
    print("Patch-11 aplicado.")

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

    print("Pronto. Teste: crie uma sala e clique em 'Entrar' na")
    print("sua propria sala na lista. Tem que aparecer a mensagem")
    print("'Esta sala é sua! Espere outro jogador entrar.' e voce")
    print("NAO pode ir para o tabuleiro.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
