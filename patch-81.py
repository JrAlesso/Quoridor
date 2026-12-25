# PATCH-81: Desafio sem card de sala
# Pedido do Alessandro: quem desafia so envia o convite, sem abrir
# o card de nome/senha da sala, e fica livre pra qualquer outra
# acao no jogo. Se aceito, e chamado direto pro tabuleiro de onde
# estiver; se recusado, recebe a mensagem onde estiver. Se ele
# comecar outra partida/sala enquanto aguarda, o desafio cancela
# sozinho e o aviso some da tela do desafiado. Exige o patch-80.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function desafiarJogador(alvo){"""
A2="""    function avisoDesafio(msg){
      var b=document.getElementById('desafio-aviso');
      if(!b){b=document.createElement('div');b.id='desafio-aviso';b.style.cssText='position:fixed;bottom:24px;left:50%;transform:translateX(-50%);z-index:2000;background:rgba(26,20,16,0.97);border:2px solid #ffd700;border-radius:16px;padding:12px 18px;color:#f0e6d3;text-align:center;box-shadow:0 10px 40px rgba(0,0,0,0.8);max-width:92vw;font-weight:bold;';document.body.appendChild(b);}
      b.textContent=msg;b.style.display='block';
      clearTimeout(window._desafioAvisoTimer);
      window._desafioAvisoTimer=setTimeout(function(){b.style.display='none';},4500);
    }
    function cancelarDesafioPendente(avisar){
      if(!window._desafioPendenteId)return;
      var id=window._desafioPendenteId;
      window._desafioCanceladoId=id;
      window._desafioPendenteId=null;window._desafioPendenteAlvo=null;
      db.collection('salas').doc(id).delete().catch(function(){});
      if(typeof salaAtual!='undefined'&&salaAtual===id&&typeof limparOnline=='function')limparOnline();
      if(avisar)avisoDesafio('Desafio cancelado.');
    }
    function desafiarJogador(alvo){"""
B1="""      if(typeof isOnlineMode!='undefined'&&isOnlineMode&&salaAtual){alert('Você já tem uma sala aberta ou está numa partida.');return;}"""
B2="""      if(window._desafioPendenteId){cancelarDesafioPendente(false);}else if(typeof isOnlineMode!='undefined'&&isOnlineMode&&salaAtual){alert('Você já tem uma sala aberta ou está numa partida.');return;}"""
C1="""        snap.forEach(function(d){var dt=d.data();if(dt.status!=='esperando'&&dt.status!=='em_andamento')return;"""
C2="""        snap.forEach(function(d){if(d.id===window._desafioCanceladoId)return;var dt=d.data();if(dt.status!=='esperando'&&dt.status!=='em_andamento')return;"""
D1="""        if(typeof closeInspect=='function')closeInspect();
        if(typeof closeRanking=='function')closeRanking();
        document.getElementById('sala-overlay').classList.add('show');
        document.getElementById('sala-lista').innerHTML='';
        document.getElementById('sala-status').textContent='⚔️ Desafiando '+alvo+'...';
        criarSala(currentUser,'','⚔️ Desafio pra '+alvo,alvo);"""
D2="""        if(typeof closeInspect=='function')closeInspect();
        avisoDesafio('⚔️ Desafio enviado pra '+alvo+'. Aguardando resposta...');
        criarSala(currentUser,'','⚔️ Desafio pra '+alvo,alvo);"""
E1="""        document.getElementById('sala-status').innerHTML = desafioPara ? ('⚔️ Desafio enviado pra ' + desafioPara + '! Aguardando ele aceitar...') : ('Sala criada! Aguardando oponente...<br><small>ID: ' + salald + '</small>');"""
E2="""        if (desafioPara) { window._desafioPendenteId = salald; window._desafioPendenteAlvo = desafioPara; }
        document.getElementById('sala-status').innerHTML = desafioPara ? ('⚔️ Desafio enviado pra ' + desafioPara + '! Aguardando ele aceitar...') : ('Sala criada! Aguardando oponente...<br><small>ID: ' + salald + '</small>');"""
F1="""          if (data.status === 'em_andamento' && data.jogador2) {
            document.getElementById('sala-overlay').classList.remove('show');
            iniciarJogoOnline(salald, nomeJogador, data);
          } else if (data.desafioRecusado) {
            document.getElementById('sala-status').textContent = data.desafioMotivo === 'em_partida' ? 'O jogador desafiado está em uma partida no momento.' : 'O jogador recusou o desafio.';
          } else if (data.status === 'esperando') {"""
F2="""          if (data.status === 'em_andamento' && data.jogador2) {
            window._desafioPendenteId = null; window._desafioPendenteAlvo = null;
            document.getElementById('sala-overlay').classList.remove('show');
            document.getElementById('inspect-overlay').classList.remove('show');
            document.getElementById('ranking-overlay').classList.remove('show');
            iniciarJogoOnline(salald, nomeJogador, data);
          } else if (data.desafioRecusado) {
            var _msgRecusa = data.desafioMotivo === 'em_partida' ? 'O jogador desafiado está em uma partida no momento.' : 'O jogador recusou o desafio.';
            window._desafioPendenteId = null; window._desafioPendenteAlvo = null;
            if (typeof limparOnline === 'function') limparOnline();
            db.collection('salas').doc(salald).delete().catch(function(){});
            avisoDesafio(_msgRecusa);
          } else if (data.status === 'esperando') {"""
G1="""    function prepararConfiguracao(vsIA) {
      resetAllGameState();"""
G2="""    function prepararConfiguracao(vsIA) {
      cancelarDesafioPendente(true);
      resetAllGameState();"""
H1="""    function entrarSala(salald, nomeJogador, isCriador, senhaFornecida) {
      var salaRef = db.collection('salas').doc(salald);"""
H2="""    function entrarSala(salald, nomeJogador, isCriador, senhaFornecida) {
      if (window._desafioPendenteId && window._desafioPendenteId !== salald) cancelarDesafioPendente(true);
      var salaRef = db.collection('salas').doc(salald);"""
I1="""        if (isOnlineMode && salaAtual) {
          document.getElementById('sala-status').textContent = '❌ Você já tem uma sala aberta. Aguarde um oponente entrar.';
          return;
        }"""
I2="""        if (window._desafioPendenteId) { cancelarDesafioPendente(true); }
        else if (isOnlineMode && salaAtual) {
          document.getElementById('sala-status').textContent = '❌ Você já tem uma sala aberta. Aguarde um oponente entrar.';
          return;
        }"""
J1="""          _snap.forEach(function(_d) {
            var _data = _d.data();"""
J2="""          _snap.forEach(function(_d) {
            if (_d.id === window._desafioCanceladoId) return;
            var _data = _d.data();"""
K1="""      var item=fila.shift();window._desafioMostrando=true;"""
K2="""      var item=fila.shift();window._desafioMostrando=true;window._desafioMostrandoId=item.id;"""
L1="""      ok.onclick=function(){b.style.display='none';window._desafioMostrando=false;exibirDesafio();"""
L2="""      ok.onclick=function(){b.style.display='none';window._desafioMostrando=false;window._desafioMostrandoId=null;exibirDesafio();"""
M1="""      no.onclick=function(){b.style.display='none';window._desafioMostrando=false;db.collection('salas')"""
M2="""      no.onclick=function(){b.style.display='none';window._desafioMostrando=false;window._desafioMostrandoId=null;db.collection('salas')"""
N1="""        window._vigiaDesafioOff=db.collection('salas').where('desafioPara','==',eu).onSnapshot(function(snap){
          snap.forEach(function(d){"""
N2="""        window._vigiaDesafioOff=db.collection('salas').where('desafioPara','==',eu).onSnapshot(function(snap){
          var _vivos={};snap.forEach(function(d){var _dt=d.data();if(_dt.status==='esperando'&&!_dt.desafioRecusado)_vivos[d.id]=true;});
          window._desafioFila=(window._desafioFila||[]).filter(function(it){return _vivos[it.id];});
          if(window._desafioMostrandoId&&!_vivos[window._desafioMostrandoId]){var _b=document.getElementById('desafio-banner');if(_b)_b.style.display='none';window._desafioMostrando=false;window._desafioMostrandoId=null;exibirDesafio();}
          snap.forEach(function(d){"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function avisoDesafio(msg){' in js:
    print('PATCH-81 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2),('F',F1,F2),('G',G1,G2),('H',H1,H2),('I',I1,I2),('J',J1,J2),('K',K1,K2),('L',L1,L2),('M',M1,M2),('N',N1,N2)]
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
print('PATCH-81 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
