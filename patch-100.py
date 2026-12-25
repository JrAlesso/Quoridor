# PATCH-100: Auditoria I19 - entrar pela lista recusava o desafio
# Entrar num desafio pela lista de salas recusava o proprio
# desafio antes de entrar, e a entrada falhava. Agora a sala que
# voce esta entrando fica de fora da recusa. De quebra, entrar
# em sala no meio de uma partida e bloqueado com aviso, e sua
# sala esperando antiga e fechada ao entrar em outra.
# Exige o patch-99.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function recusarDesafiosRecebidos(motivo){
      var ids=[];
      if(window._desafioMostrandoId)ids.push(window._desafioMostrandoId);
      (window._desafioFila||[]).forEach(function(it){ids.push(it.id);});"""
A2="""    function recusarDesafiosRecebidos(motivo,excetoId){
      var ids=[];
      if(window._desafioMostrandoId&&window._desafioMostrandoId!==excetoId)ids.push(window._desafioMostrandoId);
      (window._desafioFila||[]).forEach(function(it){if(it.id!==excetoId)ids.push(it.id);});"""
B1="""    function entrarSala(salald, nomeJogador, isCriador, senhaFornecida) {
      recusarDesafiosRecebidos('em_partida');
      if (window._desafioPendenteId && window._desafioPendenteId !== salald) cancelarDesafioPendente(true);"""
B2="""    function entrarSala(salald, nomeJogador, isCriador, senhaFornecida) {
      if (typeof gameActive !== 'undefined' && gameActive) {
        var _stEntra = document.getElementById('sala-status');
        if (_stEntra) _stEntra.textContent = '❌ Você já está numa partida.';
        if (typeof avisoDesafio === 'function') avisoDesafio('Você já está numa partida.');
        return;
      }
      recusarDesafiosRecebidos('em_partida', salald);
      if (window._desafioPendenteId && window._desafioPendenteId !== salald) cancelarDesafioPendente(true);
      else if (typeof isOnlineMode !== 'undefined' && isOnlineMode && salaAtual && salaAtual !== salald) {
        var _salaAntiga = salaAtual;
        var _refAntiga = db.collection('salas').doc(_salaAntiga);
        db.runTransaction(function(tx){return tx.get(_refAntiga).then(function(d){if(d.exists&&d.data().status==='esperando')tx.delete(_refAntiga);});}).catch(function(){});
        if (typeof limparOnline === 'function') limparOnline();
      }"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'excetoId' in js:
    print('PATCH-100 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2)]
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
print('PATCH-100 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
