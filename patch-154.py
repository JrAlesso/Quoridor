# PATCH-154: Sair pelo menu = desistir, card profissional
# Confirm generico sai. Fugir online com oponente aplica
# -50 igual desistir. Exige o patch-153.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function confirmarRemoverAmigo(id,nome){"""
A2="""    window.confirmarAcaoJogo=function(titulo,texto,botao,cb){var ov=document.getElementById('amigos-confirmar-overlay');if(!ov){if(confirm(texto))cb();return;}ov.querySelector('h2').textContent=titulo;document.getElementById('amigos-confirmar-texto').textContent=texto;var br=document.getElementById('amigos-confirmar-remover');br.textContent=botao;ov.classList.add('show');document.getElementById('amigos-confirmar-cancelar').onclick=function(){ov.classList.remove('show');};br.onclick=function(){ov.classList.remove('show');cb();};};
    function confirmarRemoverAmigo(id,nome){"""
B1="""        if (!confirm('Tem certeza que deseja desistir? Você perderá a partida e -50 de ELO.')) return;"""
B2="""        if (!window._desistirConfirmado) { if (typeof window.confirmarAcaoJogo === 'function') window.confirmarAcaoJogo('Desistir da partida?', 'Você perderá a partida e -50 de ELO. O oponente vence na hora.', 'Desistir', function(){ window._desistirConfirmado = true; desistirPartida(); window._desistirConfirmado = false; }); return; }"""
C1="""    document.getElementById('btnBackMenu').addEventListener('click', function() {
      if (G.over || confirm('Sair da partida atual?')) goToLobby();
    });"""
C2="""    document.getElementById('btnBackMenu').addEventListener('click', function() {
      if (G.over) { goToLobby(); return; }
      if (typeof isOnlineMode !== 'undefined' && isOnlineMode && salaAtual && G.p2Name && G.p2Name !== 'Aguardando...' && G.p2Name !== 'Player 2' && typeof desistirPartida === 'function') { desistirPartida(); return; }
      if (typeof window.confirmarAcaoJogo === 'function') window.confirmarAcaoJogo('Sair da partida?', 'A partida atual será encerrada.', 'Sair', goToLobby);
      else if (confirm('Sair da partida atual?')) goToLobby();
    });"""
D1="""tx.textContent='Você vai remover '"""
D2="""ov.querySelector('h2').textContent='Remover amigo?';document.getElementById('amigos-confirmar-remover').textContent='Remover';tx.textContent='Você vai remover '"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'window.confirmarAcaoJogo=function' in js:
    print('PATCH-154 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2)]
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
print('PATCH-154 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
