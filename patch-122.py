# PATCH-122: Amigos fases 3+4 - tela de Amigos
# Botao Amigos do menu abre a tela: pedidos recebidos com
# aceitar/recusar, lista de amigos com online, desafiar e
# remover, e pedidos enviados com cancelar.
# Exige o patch-121.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
HTML=os.path.join(R,'public','index.html')
CSS=os.path.join(R,'public','style.css')
A1="""<div style="opacity:0.5" class="modo-btn" id="btn-amigos"><span class="icon">👥</span><div class="info"><div class="title">Amigos</div><div class="desc">Em breve</div></div><span class="arrow"></span></div>"""
A2="""<div class="modo-btn" id="btn-amigos"><span class="icon">👥</span><div class="info"><div class="title">Amigos</div></div><span class="arrow"></span></div>"""
B1="""<button id="btn-close-ranking">FECHAR</button></div></div>"""
B2="""<button id="btn-close-ranking">FECHAR</button></div></div>
  <div id="amigos-overlay"><div id="amigos-card"><h2>AMIGOS <button class="close-btn" id="amigos-close">✕</button></h2><div class="ranking-subtitulo" id="amigos-subtitulo"></div><div class="amigos-list" id="amigos-list"></div><button id="btn-close-amigos">FECHAR</button></div></div>"""
C1="""#ranking-overlay,#skins-overlay"""
C2="""#ranking-overlay,#amigos-overlay,#skins-overlay"""
D1="""#ranking-overlay.show,#skins-overlay.show"""
D2="""#ranking-overlay.show,#amigos-overlay.show,#skins-overlay.show"""
E1="""#ranking-card,#skins-card"""
E2="""#ranking-card,#amigos-card,#skins-card"""
F1="""#ranking-card h2,#skins-card h2"""
F2="""#ranking-card h2,#amigos-card h2,#skins-card h2"""
G1="""#ranking-card h2 .close-btn,#skins-card h2 .close-btn"""
G2="""#ranking-card h2 .close-btn,#amigos-card h2 .close-btn,#skins-card h2 .close-btn"""
H1="""    .ranking-offline-dot{background:#e74c3c;box-shadow:0 0 6px rgba(231,76,60,0.7)}"""
H2="""    .ranking-offline-dot{background:#e74c3c;box-shadow:0 0 6px rgba(231,76,60,0.7)}
    .amigos-list{overflow-y:auto;display:flex;flex-direction:column;gap:8px}
    .amigos-secao{color:#d4a373;font-weight:900;font-size:13px;margin-top:8px}
    .amigo-row{display:flex;align-items:center;gap:10px;background:rgba(255,215,140,0.06);border:1px solid rgba(255,215,140,0.14);border-radius:12px;padding:10px}
    .amigo-info{flex:1;min-width:0}
    .amigo-nome{font-weight:900;color:#f0e6d3;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
    .amigo-sub{color:#b8a99a;font-size:12px}
    .amigo-btn{background:rgba(255,215,140,0.12);border:1px solid rgba(255,215,0,0.45);color:#ffd700;border-radius:10px;padding:8px 10px;font-weight:800;cursor:pointer}
    .amigo-btn.recusar{border-color:rgba(233,69,96,0.5);color:#e94560;background:rgba(233,69,96,0.08)}
    #btn-close-amigos{margin-top:14px;background:rgba(255,215,140,0.12);border:1px solid rgba(255,215,0,0.45);color:#ffd700;border-radius:12px;padding:12px;font-weight:bold;cursor:pointer}"""
I1="""    function posicaoUnica(lista,nome){"""
I2="""    function openAmigos(){var ov=document.getElementById('amigos-overlay');if(!ov)return;ov.classList.add('show');renderAmigos();}
    function closeAmigos(){var ov=document.getElementById('amigos-overlay');if(ov)ov.classList.remove('show');}
    function renderAmigos(){var l=document.getElementById('amigos-list');var sub=document.getElementById('amigos-subtitulo');if(!l)return;var meuUid=window.currentUserId;if(!meuUid){l.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">Entre na sua conta pra ver os amigos.</div>';return;}l.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">Carregando...</div>';db.collection('amizades').where('membros','array-contains',meuUid).get().then(function(s){var pedidos=[],amigos=[],enviados=[];s.forEach(function(d){var a=d.data()||{};a.id=d.id;if(a.status==='aceita')amigos.push(a);else if(a.para===meuUid)pedidos.push(a);else enviados.push(a);});if(sub)sub.textContent=amigos.length+(amigos.length===1?' amigo':' amigos');function outro(a){return a.de===meuUid?{uid:a.para,nome:a.paraNome}:{uid:a.de,nome:a.deNome};}function linha(a,tipo){var o=outro(a);var jog=(window._rankingJogadores||[]).filter(function(p){return p.uid===o.uid;});var on=jog.length&&rankingOnline(jog[0]);var botoes=tipo==='pedido'?'<button class="amigo-btn" data-acao="aceitar" data-id="'+a.id+'">Aceitar</button><button class="amigo-btn recusar" data-acao="recusar" data-id="'+a.id+'">Recusar</button>':tipo==='amigo'?'<button class="amigo-btn" data-acao="desafiar" data-nome="'+escHtml(o.nome)+'">⚔️</button><button class="amigo-btn recusar" data-acao="remover" data-id="'+a.id+'">Remover</button>':'<button class="amigo-btn recusar" data-acao="cancelar" data-id="'+a.id+'">Cancelar</button>';return '<div class="amigo-row">'+rankingAvatarHtml(o.nome,jog.length?jog[0].sk:'classic','ranking-avatar')+'<span class="amigo-info"><div class="amigo-nome"><span class="ranking-online-dot'+(on?'':' ranking-offline-dot')+'"></span>'+escHtml(o.nome)+'</div><div class="amigo-sub">'+(on?'Online':'Offline')+(jog.length?' • '+jog[0].e+' ELO':'')+'</div></span>'+botoes+'</div>';}var h='';if(pedidos.length)h+='<div class="amigos-secao">📩 Pedidos recebidos</div>'+pedidos.map(function(a){return linha(a,'pedido');}).join('');h+='<div class="amigos-secao">👥 Amigos</div>'+(amigos.length?amigos.map(function(a){return linha(a,'amigo');}).join(''):'<div style="color:#b8a99a;padding:6px">Nenhum amigo ainda. Adicione pelo perfil de um jogador na Classificação.</div>');if(enviados.length)h+='<div class="amigos-secao">⏳ Pedidos enviados</div>'+enviados.map(function(a){return linha(a,'enviado');}).join('');l.innerHTML=h;pintarSkinsRanking(l);}).catch(function(){l.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">Não foi possível carregar os amigos.</div>';});}
    function acaoAmigos(ev){var b=ev.target.closest('[data-acao]');if(!b)return;var acao=b.getAttribute('data-acao'),id=b.getAttribute('data-id'),nome=b.getAttribute('data-nome');if(acao==='desafiar'){closeAmigos();desafiarJogador(nome);return;}b.disabled=true;var ref=db.collection('amizades').doc(id);var p=acao==='aceitar'?ref.update({status:'aceita',aceitoEm:Date.now()}):ref.delete();p.then(function(){if(acao==='aceitar')avisoDesafio('Agora vocês são amigos! 🎉');renderAmigos();}).catch(function(){b.disabled=false;avisoDesafio('Não foi possível concluir.');});}
    function posicaoUnica(lista,nome){"""
J1="""    document.getElementById('btn-amigos').addEventListener('click', function(){ alert('Amigos em breve!'); });"""
J2="""    document.getElementById('btn-amigos').addEventListener('click', openAmigos);
    document.getElementById('amigos-close').addEventListener('click', closeAmigos);
    document.getElementById('btn-close-amigos').addEventListener('click', closeAmigos);
    document.getElementById('amigos-list').addEventListener('click', acaoAmigos);"""
try:
    js=open(JS,encoding='utf-8').read()
    html=open(HTML,encoding='utf-8').read()
    css=open(CSS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function openAmigos(){' in js:
    print('PATCH-122 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2,'html'),('B',B1,B2,'html'),('C',C1,C2,'css'),('D',D1,D2,'css'),('E',E1,E2,'css'),('F',F1,F2,'css'),('G',G1,G2,'css'),('H',H1,H2,'css'),('I',I1,I2,'js'),('J',J1,J2,'js')]
conteudo={'js':js,'html':html,'css':css}
ck=[(n,conteudo[t].count(a)) for n,a,b,t in pares]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in [JS,HTML,CSS]:
    shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
for n,a,b,t in pares:
    conteudo[t]=conteudo[t].replace(a,b)
open(JS,'w',encoding='utf-8').write(conteudo['js'])
open(HTML,'w',encoding='utf-8').write(conteudo['html'])
open(CSS,'w',encoding='utf-8').write(conteudo['css'])
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in [JS,HTML,CSS]:shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-122 aplicado. node --check: OK')
print('script.js linhas:',len(conteudo['js'].splitlines()))
