# PATCH-95: Correcao da auditoria Q9 - aceitar x cancelar
# Aceitar o desafio e o desafiador cancelar no mesmo instante
# podia apagar a sala com a partida ja comecando, deixando um
# jogador sozinho no tabuleiro fantasma. Agora entrar na sala e
# cancelar o desafio sao transacoes: quem chegar primeiro ganha,
# o outro recebe aviso. E se a sala sumir no meio da partida, o
# jogador volta pro lobby com aviso em vez de ficar preso.
# Exige o patch-94.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        salaRef.update({ jogador2: nomeJogador, status: 'em_andamento', lastSeen2: Date.now(), turnoInicio: Date.now(), skin2: (typeof getStats === 'function' ? getStats().equippedSkin : 'classic') || 'classic' })
          .then(function() { return salaRef.get(); })
          .then(function(doc2) {
            document.getElementById('sala-overlay').classList.remove('show');
            iniciarJogoOnline(salald, nomeJogador, doc2.data());
          })
          .catch(function(err) {
            document.getElementById('sala-status').textContent = '❌ Erro ao entrar: ' + err.message;
          });"""
A2="""        var _entrada = { jogador2: nomeJogador, status: 'em_andamento', lastSeen2: Date.now(), turnoInicio: Date.now(), skin2: (typeof getStats === 'function' ? getStats().equippedSkin : 'classic') || 'classic' };
        db.runTransaction(function(tx) {
          return tx.get(salaRef).then(function(docTx) {
            if (!docTx.exists) throw new Error('sala_indisponivel');
            var dTx = docTx.data();
            if (dTx.status !== 'esperando' || dTx.desafioRecusado) throw new Error('sala_indisponivel');
            if (dTx.jogador2 && dTx.jogador2 !== nomeJogador) throw new Error('sala_indisponivel');
            if (dTx.desafioPara && dTx.desafioPara.toLowerCase() !== nomeJogador.toLowerCase()) throw new Error('sala_indisponivel');
            tx.update(salaRef, _entrada);
            return Object.assign({}, dTx, _entrada);
          });
        }).then(function(dataFinal) {
            document.getElementById('sala-overlay').classList.remove('show');
            iniciarJogoOnline(salald, nomeJogador, dataFinal);
          })
          .catch(function(err) {
            var _msgEntra = err && err.message === 'sala_indisponivel' ? '❌ Esta sala não está mais disponível.' : '❌ Erro ao entrar: ' + err.message;
            document.getElementById('sala-status').textContent = _msgEntra;
            if (typeof avisoDesafio === 'function') avisoDesafio(_msgEntra);
          });"""
B1="""      db.collection('salas').doc(id).delete().catch(function(){});"""
B2="""      var _refCancela=db.collection('salas').doc(id);
      db.runTransaction(function(tx){return tx.get(_refCancela).then(function(d){if(d.exists&&d.data().status==='esperando')tx.delete(_refCancela);});}).catch(function(){});"""
C1="""      salaUnsubscribe = db.collection('salas').doc(salald).onSnapshot(function(doc) {
        if (!doc.exists) return;
        var novoData = doc.data();"""
C2="""      salaUnsubscribe = db.collection('salas').doc(salald).onSnapshot(function(doc) {
        if (!doc.exists) {
          if (isOnlineMode && salaAtual === salald && !G.over) {
            G.over = true;
            if (window._hbInterval) clearInterval(window._hbInterval);
            if (typeof avisoDesafio === 'function') avisoDesafio('A partida foi encerrada.');
            if (typeof limparOnline === 'function') limparOnline();
            if (typeof goToLobby === 'function') goToLobby();
          }
          return;
        }
        var novoData = doc.data();"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'sala_indisponivel' in js:
    print('PATCH-95 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-95 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
