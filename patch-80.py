# PATCH-80: Classificacao - desafiar jogador (ultimo item da 4a rodada)
# Botao "Desafiar" no perfil do jogador: cria a sala marcada como
# desafio pra ele (desafioPara), ele recebe aviso na tela com
# Aceitar/Recusar, a sala nao aparece na lista publica pros outros
# e so o desafiado consegue entrar. Reusa criarSala/entrarSala.
# Exige o patch-79.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function conquistas(o){"""
A2="""    function desafiarJogador(alvo){
      if(!currentUser){alert('Faça login primeiro.');return;}
      if(alvo===currentUser)return;
      if(typeof isOnlineMode!='undefined'&&isOnlineMode&&salaAtual){alert('Você já tem uma sala aberta ou está numa partida.');return;}
      function emPartida(snap,lado){var achou=false;snap.forEach(function(d){var dt=d.data();if(dt.status!=='em_andamento')return;var ls=lado===1?(dt.lastSeen1||0):(dt.lastSeen2||0);if(Date.now()-ls<90000)achou=true;});return achou;}
      Promise.all([db.collection('salas').where('jogador1','==',alvo).get(),db.collection('salas').where('jogador2','==',alvo).get()]).then(function(rs){
        if(emPartida(rs[0],1)||emPartida(rs[1],2)){alert('O jogador desafiado está em uma partida no momento.');return;}
        return db.collection('salas').where('jogador1','==',currentUser).get().then(function(snap){
        var jaTem=false;
        snap.forEach(function(d){var dt=d.data();if(dt.status!=='esperando'&&dt.status!=='em_andamento')return;var vivo=(Date.now()-(dt.lastSeen1||0)<300000)||(dt.status==='em_andamento'&&Date.now()-(dt.lastSeen2||0)<30000);if(vivo)jaTem=true;else db.collection('salas').doc(d.id).delete().catch(function(){});});
        if(jaTem){alert('Você já tem uma sala aberta. Feche ela antes de desafiar.');return;}
        if(typeof closeInspect=='function')closeInspect();
        if(typeof closeRanking=='function')closeRanking();
        document.getElementById('sala-overlay').classList.add('show');
        document.getElementById('sala-lista').innerHTML='';
        document.getElementById('sala-status').textContent='⚔️ Desafiando '+alvo+'...';
        criarSala(currentUser,'','⚔️ Desafio pra '+alvo,alvo);
        });
      }).catch(function(){alert('Erro ao desafiar. Tente de novo.');});
    }
    function exibirDesafio(){
      if(window._desafioMostrando)return;
      var fila=window._desafioFila||[];
      if(!fila.length)return;
      var item=fila.shift();window._desafioMostrando=true;
      var b=document.getElementById('desafio-banner');
      if(!b){b=document.createElement('div');b.id='desafio-banner';b.style.cssText='position:fixed;top:16px;left:50%;transform:translateX(-50%);z-index:2000;background:rgba(26,20,16,0.97);border:2px solid #ffd700;border-radius:16px;padding:14px 18px;color:#f0e6d3;text-align:center;box-shadow:0 10px 40px rgba(0,0,0,0.8);max-width:92vw;font-weight:bold;';document.body.appendChild(b);}
      b.innerHTML='';
      var msg=document.createElement('div');msg.textContent='⚔️ '+item.quem+' te desafiou pra uma partida!';b.appendChild(msg);
      var row=document.createElement('div');row.style.cssText='margin-top:10px;display:flex;gap:10px;justify-content:center;';
      var ok=document.createElement('button');ok.textContent='✅ Aceitar';ok.style.cssText='background:#ffd700;border:none;color:#1a1410;border-radius:10px;padding:8px 18px;font-weight:bold;cursor:pointer;';
      var no=document.createElement('button');no.textContent='❌ Recusar';no.style.cssText='background:rgba(212,163,115,0.15);border:1px solid #d4a373;color:#d4a373;border-radius:10px;padding:8px 18px;font-weight:bold;cursor:pointer;';
      ok.onclick=function(){b.style.display='none';window._desafioMostrando=false;exibirDesafio();if(typeof isOnlineMode!='undefined'&&isOnlineMode&&salaAtual){alert('Você já está numa sala ou partida.');return;}if(typeof closeInspect=='function')closeInspect();if(typeof closeRanking=='function')closeRanking();entrarSala(item.id,currentUser,false,'');};
      no.onclick=function(){b.style.display='none';window._desafioMostrando=false;db.collection('salas').doc(item.id).update({desafioRecusado:true}).catch(function(){});exibirDesafio();};
      row.appendChild(ok);row.appendChild(no);b.appendChild(row);
      b.style.display='block';
    }
    function vigiaDesafios(){
      if(window._vigiaDesafioTimer)return;
      window._vigiaDesafioTimer=setInterval(function(){
        var eu=(typeof currentUser!='undefined')?currentUser:null;
        if(eu===window._vigiaDesafioQuem)return;
        if(window._vigiaDesafioOff){try{window._vigiaDesafioOff();}catch(e){}window._vigiaDesafioOff=null;}
        window._vigiaDesafioQuem=eu;
        if(!eu)return;
        window._desafiosVistos=window._desafiosVistos||{};
        window._desafioFila=window._desafioFila||[];
        window._vigiaDesafioOff=db.collection('salas').where('desafioPara','==',eu).onSnapshot(function(snap){
          snap.forEach(function(d){var dt=d.data();if(dt.status!=='esperando'||dt.desafioRecusado||dt.jogador1===eu)return;if(Date.now()-(dt.lastSeen1||0)>120000)return;if(window._desafiosVistos[d.id])return;window._desafiosVistos[d.id]=true;if(typeof gameActive!='undefined'&&gameActive){db.collection('salas').doc(d.id).update({desafioRecusado:true,desafioMotivo:'em_partida'}).catch(function(){});return;}window._desafioFila.push({id:d.id,quem:dt.jogador1});exibirDesafio();});
        },function(){});
      },4000);
    }
    vigiaDesafios();
    function conquistas(o){"""
B1="""function render(arr){content.innerHTML='';for(var i=0;i<arr.length;i++){var it=document.createElement('div');it.className='inspect-item';it.innerHTML='<span class="label">'+arr[i].label+'</span><span class="value">'+arr[i].value+'</span>';content.appendChild(it);}}"""
B2="""function render(arr,comDesafio){content.innerHTML='';for(var i=0;i<arr.length;i++){var it=document.createElement('div');it.className='inspect-item';it.innerHTML='<span class="label">'+arr[i].label+'</span><span class="value">'+arr[i].value+'</span>';content.appendChild(it);}if(comDesafio&&nome!==currentUser){var bt=document.createElement('button');bt.textContent='⚔️ Desafiar '+nome;bt.style.cssText='width:100%;margin-top:14px;background:#ffd700;border:none;color:#1a1410;border-radius:12px;padding:12px;font-weight:bold;font-size:15px;cursor:pointer;';bt.onclick=function(){desafiarJogador(nome);};content.appendChild(bt);}}"""
C1="""render(dados((userDoc.data().stats)||{}));"""
C2="""render(dados((userDoc.data().stats)||{}),true);"""
D1="""    function criarSala(nomeJogador, senha, nomeSala) {"""
D2="""    function criarSala(nomeJogador, senha, nomeSala, desafioPara) {"""
E1="""        senha: senha || ''
      };"""
E2="""        senha: senha || '',
        desafioPara: desafioPara || ''
      };"""
F1="""        document.getElementById('sala-status').innerHTML = 'Sala criada! Aguardando oponente...<br><small>ID: ' + salald + '</small>';"""
F2="""        document.getElementById('sala-status').innerHTML = desafioPara ? ('⚔️ Desafio enviado pra ' + desafioPara + '! Aguardando ele aceitar...') : ('Sala criada! Aguardando oponente...<br><small>ID: ' + salald + '</small>');"""
G1="""          } else if (data.status === 'esperando') {
            document.getElementById('sala-status').textContent = 'Aguardando oponente entrar...';
          }"""
G2="""          } else if (data.desafioRecusado) {
            document.getElementById('sala-status').textContent = data.desafioMotivo === 'em_partida' ? 'O jogador desafiado está em uma partida no momento.' : 'O jogador recusou o desafio.';
          } else if (data.status === 'esperando') {
            document.getElementById('sala-status').textContent = data.desafioPara ? ('⚔️ Aguardando ' + data.desafioPara + ' aceitar o desafio...') : 'Aguardando oponente entrar...';
          }"""
H1="""        if (data.jogador1 === nomeJogador) {
          document.getElementById('sala-status').textContent = '❌ Esta sala é sua! Espere outro jogador entrar.';
          return;
        }"""
H2="""        if (data.jogador1 === nomeJogador) {
          document.getElementById('sala-status').textContent = '❌ Esta sala é sua! Espere outro jogador entrar.';
          return;
        }
        if (data.desafioPara && data.desafioPara !== nomeJogador) {
          document.getElementById('sala-status').textContent = '❌ Esta sala é um desafio para outro jogador.';
          return;
        }"""
I1="""          snapshot.forEach(function(doc) {
            var data = doc.data();"""
I2="""          snapshot.forEach(function(doc) {
            var data = doc.data();
            if (data.desafioPara && data.desafioPara !== currentUser) return;"""
J1="""            var jogador = data.nomeSala || data.jogador1 || 'Anônimo'; // NOME DA SALA: mostra o nome digitado, nao o jogador"""
J2="""            var jogador = (data.desafioPara && data.desafioPara === currentUser) ? ('⚔️ ' + data.jogador1 + ' te desafiou!') : (data.nomeSala || data.jogador1 || 'Anônimo'); // NOME DA SALA: mostra o nome digitado, nao o jogador"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function desafiarJogador(alvo){' in js:
    print('PATCH-80 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2),('F',F1,F2),('G',G1,G2),('H',H1,H2),('I',I1,I2),('J',J1,J2)]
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
print('PATCH-80 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
