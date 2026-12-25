# PATCH-124: Amigos passo 1 - buscar e adicionar na tela
# Campo de busca no card Amigos: digita o nome, acha o jogador
# e manda o pedido sem sair da tela. Exige o patch-122.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
HTML=os.path.join(R,'public','index.html')
A1="""<div class="ranking-subtitulo" id="amigos-subtitulo"></div>"""
A2="""<div class="ranking-subtitulo" id="amigos-subtitulo"></div><div class="ranking-busca-wrap"><input id="amigos-busca" type="text" placeholder="🔎 Buscar jogador pra adicionar..." autocomplete="off"></div><div id="amigos-busca-resultado"></div>"""
B1="""    function openAmigos(){"""
B2="""    function buscarAmigo(){var inp=document.getElementById('amigos-busca');var res=document.getElementById('amigos-busca-resultado');if(!inp||!res)return;var termo=inp.value.trim().toLowerCase();if(termo.length<2){res.innerHTML='';return;}function desenhar(lista){var achados=lista.filter(function(p){return p.n.toLowerCase().indexOf(termo)>=0&&p.n.toLowerCase()!==(currentUser||'').toLowerCase();}).slice(0,5);if(!achados.length){res.innerHTML='<div style="color:#b8a99a;padding:6px">Nenhum jogador com esse nome.</div>';return;}res.innerHTML=achados.map(function(p){return '<div class="amigo-row">'+rankingAvatarHtml(p.n,p.sk,'ranking-avatar')+'<span class="amigo-info"><div class="amigo-nome"><span class="ranking-online-dot'+(rankingOnline(p)?'':' ranking-offline-dot')+'"></span>'+escHtml(p.n)+'</div><div class="amigo-sub">'+p.e+' ELO</div></span><button class="amigo-btn" data-adicionar="'+escHtml(p.n)+'">➕ Adicionar</button></div>';}).join('');pintarSkinsRanking(res);}if(window._rankingJogadores){desenhar(window._rankingJogadores);return;}res.innerHTML='<div style="color:#b8a99a;padding:6px">Buscando...</div>';db.collection('users').get().then(function(s){window._rankingJogadores=coletarJogadoresRanking(s);desenhar(window._rankingJogadores);}).catch(function(){res.innerHTML='<div style="color:#b8a99a;padding:6px">Não foi possível buscar.</div>';});}
    function openAmigos(){"""
C1="""    document.getElementById('amigos-list').addEventListener('click', acaoAmigos);"""
C2="""    document.getElementById('amigos-list').addEventListener('click', acaoAmigos);
    document.getElementById('amigos-busca').addEventListener('input', function(){clearTimeout(window._amigosBuscaTimer);window._amigosBuscaTimer=setTimeout(buscarAmigo,300);});
    document.getElementById('amigos-busca-resultado').addEventListener('click', function(ev){var b=ev.target.closest('[data-adicionar]');if(!b)return;pedirAmizade(b.getAttribute('data-adicionar'),b);setTimeout(renderAmigos,800);});"""
try:
    js=open(JS,encoding='utf-8').read()
    html=open(HTML,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function buscarAmigo(){' in js:
    print('PATCH-124 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2,'html'),('B',B1,B2,'js'),('C',C1,C2,'js')]
conteudo={'js':js,'html':html}
ck=[(n,conteudo[t].count(a)) for n,a,b,t in pares]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in [JS,HTML]:
    shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
for n,a,b,t in pares:conteudo[t]=conteudo[t].replace(a,b)
open(JS,'w',encoding='utf-8').write(conteudo['js'])
open(HTML,'w',encoding='utf-8').write(conteudo['html'])
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in [JS,HTML]:shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-124 aplicado. node --check: OK')
print('script.js linhas:',len(conteudo['js'].splitlines()))
