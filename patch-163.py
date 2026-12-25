# PATCH-163: Revanche no fim da partida online
# Botao REVANCHE no ultimo card do fim de jogo (so online):
# volta pro lobby e desafia o mesmo oponente na hora, reusando
# o desafio que ja funciona (aceitar/recusar, expira em 60s,
# offline e em-partida barrados). Partida nova, ELO conta de novo.
# Exige o patch-162.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""              function renderCard(idx) {
                msgEl.innerHTML = cardsSeq[idx].html;
                newBtn.textContent = (idx < cardsSeq.length - 1) ? 'PRÓXIMO ▶' : 'FECHAR';
              }"""
A2="""              function renderCard(idx) {
                msgEl.innerHTML = cardsSeq[idx].html;
                newBtn.textContent = (idx < cardsSeq.length - 1) ? 'PRÓXIMO ▶' : 'FECHAR';
                if (typeof btnRevanche !== 'undefined' && btnRevanche) btnRevanche.style.display = (idx === cardsSeq.length - 1) ? 'block' : 'none';
              }"""
B1="""              renderCard(0);
              newBtn.style.display = 'block';"""
B2="""              // PATCH-163 REVANCHE: so no online, desafia o mesmo
              // oponente reusando o desafio (aceitar/recusar, 60s).
              var _revAntigo = document.getElementById('btn-revanche');
              if (_revAntigo) _revAntigo.remove();
              var btnRevanche = null;
              if (typeof isOnlineMode !== 'undefined' && isOnlineMode) {
                var _opRevanche = (G.p1Name === currentUser) ? G.p2Name : G.p1Name;
                if (_opRevanche && _opRevanche !== 'Aguardando...' && _opRevanche !== 'Player 2' && _opRevanche !== currentUser) {
                  btnRevanche = document.createElement('button');
                  btnRevanche.id = 'btn-revanche';
                  btnRevanche.textContent = '🔁 REVANCHE';
                  btnRevanche.style.cssText = 'display:none;width:100%;margin-top:14px;background:#ffd700;border:none;color:#1a1410;border-radius:12px;padding:12px;font-weight:900;font-size:15px;cursor:pointer;';
                  btnRevanche.onclick = function() {
                    btnRevanche.disabled = true;
                    btnRevanche.remove();
                    document.getElementById('win-overlay').classList.remove('show');
                    newBtn.style.display = 'none';
                    if (typeof goToLobby === 'function') goToLobby();
                    if (typeof desafiarJogador === 'function') desafiarJogador(_opRevanche);
                  };
                  msgEl.parentNode.appendChild(btnRevanche);
                }
              }

              renderCard(0);
              newBtn.style.display = 'block';"""
C1="""                // Último card — fecha e volta pro lobby
                document.getElementById('win-overlay').classList.remove('show');
                newBtn.style.display = 'none';
                if (typeof goToLobby === 'function') goToLobby();"""
C2="""                // Último card — fecha e volta pro lobby
                document.getElementById('win-overlay').classList.remove('show');
                newBtn.style.display = 'none';
                var _revFechar = document.getElementById('btn-revanche');
                if (_revFechar) _revFechar.remove();
                if (typeof goToLobby === 'function') goToLobby();"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler o arquivo -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'btn-revanche' in js:
    print('PATCH-163 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2)]
ck=[(n,js.count(a)) for n,a,b in pares]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares:js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-163 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
