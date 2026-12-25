# PATCH-155: Reconexao - F5 volta pra partida
# Guarda a sala da partida em andamento (por conta) e, ao
# logar de novo, oferece voltar se ela ainda estiver viva.
# Exige o patch-154.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function limparOnline() {"""
A2="""    // RECONEXAO: a partida online em andamento fica guardada
    // neste aparelho, uma por conta. F5, fechar e reabrir ou
    // o navegador matar a aba nao abandona mais o jogo: ao
    // logar, se a sala ainda estiver em_andamento comigo
    // dentro, o jogo oferece voltar pra partida.
    function salvarPartidaOnline(sala, nome, indice) {
      try { localStorage.setItem('quoridor_partida_online_' + String(nome).toLowerCase(), JSON.stringify({ sala: sala, nome: nome, indice: indice, em: Date.now() })); } catch (e) {}
    }
    function limparPartidaSalva(nome) {
      var _n = nome || (typeof currentUser !== 'undefined' ? currentUser : null);
      if (!_n) return;
      try { localStorage.removeItem('quoridor_partida_online_' + String(_n).toLowerCase()); } catch (e) {}
    }
    function tentarVoltarPartida(nome) {
      if (!nome || window._voltandoPartida) return;
      if (salaAtual || (typeof gameActive !== 'undefined' && gameActive)) return;
      var salvo = null;
      try { salvo = JSON.parse(localStorage.getItem('quoridor_partida_online_' + String(nome).toLowerCase()) || 'null'); } catch (e) {}
      if (!salvo || !salvo.sala) return;
      // Partida guardada ha mais de 5 minutos ja morreu
      // (W.O. de 30s do outro lado): apaga em silencio.
      if (!salvo.em || Date.now() - salvo.em > 300000) { limparPartidaSalva(nome); return; }
      window._voltandoPartida = true;
      db.collection('salas').doc(salvo.sala).get().then(function(doc) {
        window._voltandoPartida = false;
        if (!doc.exists) { limparPartidaSalva(nome); return; }
        var d = doc.data() || {};
        var souP1 = d.jogador1 === nome;
        var souP2 = d.jogador2 === nome;
        // Sala finalizada, apagada ou sem mim dentro: nao
        // ressuscita nada, so apaga o guardado em silencio.
        if (d.status !== 'em_andamento' || (!souP1 && !souP2)) { limparPartidaSalva(nome); return; }
        if (salaAtual || (typeof gameActive !== 'undefined' && gameActive)) return;
        var oponente = souP1 ? d.jogador2 : d.jogador1;
        var voltar = function() {
          db.collection('salas').doc(salvo.sala).get().then(function(doc2) {
            if (!doc2.exists) { limparPartidaSalva(nome); return; }
            var d2 = doc2.data() || {};
            if (d2.status !== 'em_andamento' || (d2.jogador1 !== nome && d2.jogador2 !== nome)) { limparPartidaSalva(nome); return; }
            // Sinal de vida na hora: sem isso o vigia W.O. do
            // oponente podia finalizar a sala antes do meu
            // primeiro heartbeat (10s).
            var upd = {};
            upd[d2.jogador1 === nome ? 'lastSeen1' : 'lastSeen2'] = Date.now();
            db.collection('salas').doc(salvo.sala).update(upd).catch(function(){});
            iniciarJogoOnline(salvo.sala, nome, d2);
          }).catch(function(){});
        };
        if (typeof window.confirmarAcaoJogo === 'function') {
          window.confirmarAcaoJogo('Voltar pra partida?', 'Sua partida contra ' + oponente + ' ainda está em andamento. Voltar agora?', 'Voltar', voltar);
          var _btnCancel = document.getElementById('amigos-confirmar-cancelar');
          if (_btnCancel) _btnCancel.onclick = function() { document.getElementById('amigos-confirmar-overlay').classList.remove('show'); limparPartidaSalva(nome); };
        } else {
          voltar();
        }
      }).catch(function() { window._voltandoPartida = false; });
    }

    function limparOnline() {
      limparPartidaSalva();"""
B1="""      G.meuIndice = (nomeJogador === data.jogador1) ? 0 : 1;"""
B2="""      G.meuIndice = (nomeJogador === data.jogador1) ? 0 : 1;
      salvarPartidaOnline(salald, nomeJogador, G.meuIndice);"""
C1="""        if (novoData.status === 'finalizada') {
          if (novoData.placar && novoData.placar.length === 2) { scores = novoData.placar.slice(); if (typeof atualizarPlacar === 'function') atualizarPlacar(); }"""
C2="""        if (novoData.status === 'finalizada') {
          limparPartidaSalva(nomeJogador);
          if (novoData.placar && novoData.placar.length === 2) { scores = novoData.placar.slice(); if (typeof atualizarPlacar === 'function') atualizarPlacar(); }"""
D1="""        var _souP1 = (G.meuIndice === 0);
        var _vencNome = _souP1 ? G.p2Name : G.p1Name;"""
D2="""        limparPartidaSalva();
        var _souP1 = (G.meuIndice === 0);
        var _vencNome = _souP1 ? G.p2Name : G.p1Name;"""
E1="""      updateRankDisplay(username);
      showScreen('mode-screen');
    }
    function hideAllOverlays() {"""
E2="""      updateRankDisplay(username);
      showScreen('mode-screen');
      if (typeof tentarVoltarPartida === 'function') setTimeout(function() { tentarVoltarPartida(username); }, 600);
    }
    function hideAllOverlays() {"""
F1="""    if (btnLogout) btnLogout.addEventListener('click', function () { limparDesafioAoSair(); limparAmigosAoSair(); logoutUser(); });"""
F2="""    if (btnLogout) btnLogout.addEventListener('click', function () { limparPartidaSalva(); limparDesafioAoSair(); limparAmigosAoSair(); logoutUser(); });"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function tentarVoltarPartida' in js:
    print('PATCH-155 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2),('F',F1,F2)]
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
print('PATCH-155 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
