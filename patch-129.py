# PATCH-129: Amigos separado por abas
# Abas Amigos | Recebidos | Enviados, com a quantidade em
# cada uma. A busca continua no topo. Exige o patch-127.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
HTML=os.path.join(R,'public','index.html')
CSS=os.path.join(R,'public','style.css')
A1="""<div id="amigos-busca-resultado"></div>"""
A2="""<div id="amigos-busca-resultado"></div><div class="amigos-abas"><button class="amigos-aba ativa" data-amigos-aba="amigos">Amigos</button><button class="amigos-aba" data-amigos-aba="recebidos">Recebidos</button><button class="amigos-aba" data-amigos-aba="enviados">Enviados</button></div>"""
B1="""    #btn-close-amigos{margin-top:14px;"""
B2="""    .amigos-abas{display:flex;gap:6px;margin:4px 0 12px}
    .amigos-aba{flex:1;background:rgba(255,215,140,0.08);border:1px solid rgba(212,163,115,0.35);color:#b8a99a;border-radius:999px;padding:9px 4px;font-weight:800;font-size:13px;cursor:pointer}
    .amigos-aba.ativa{background:rgba(255,215,0,0.16);border-color:#ffd700;color:#ffd700}
    #btn-close-amigos{margin-top:14px;"""
C1="""var h='';if(pedidos.length)h+='<div class="amigos-secao">📩 Pedidos recebidos</div>'+pedidos.map(function(a){return linha(a,'pedido');}).join('');h+='<div class="amigos-secao">👥 Amigos</div>'+(amigos.length?amigos.map(function(a){return linha(a,'amigo');}).join(''):'<div style="color:#b8a99a;padding:6px">Nenhum amigo ainda. Adicione pelo perfil de um jogador na Classificação.</div>');if(enviados.length)h+='<div class="amigos-secao">⏳ Pedidos enviados</div>'+enviados.map(function(a){return linha(a,'enviado');}).join('');l.innerHTML=h;"""
C2="""var aba=window._amigosAba||'amigos';document.querySelectorAll('.amigos-aba').forEach(function(b){var t=b.getAttribute('data-amigos-aba');b.classList.toggle('ativa',t===aba);b.textContent=(t==='amigos'?'Amigos ('+amigos.length+')':t==='recebidos'?'Recebidos ('+pedidos.length+')':'Enviados ('+enviados.length+')');});var h='';if(aba==='recebidos')h=pedidos.length?pedidos.map(function(a){return linha(a,'pedido');}).join(''):'<div style="color:#b8a99a;padding:6px">Nenhum pedido recebido.</div>';else if(aba==='enviados')h=enviados.length?enviados.map(function(a){return linha(a,'enviado');}).join(''):'<div style="color:#b8a99a;padding:6px">Nenhum pedido enviado.</div>';else h=amigos.length?amigos.map(function(a){return linha(a,'amigo');}).join(''):'<div style="color:#b8a99a;padding:6px">Nenhum amigo ainda. Busque um jogador acima pra adicionar.</div>';l.innerHTML=h;"""
D1="""    document.getElementById('amigos-list').addEventListener('click', acaoAmigos);"""
D2="""    document.getElementById('amigos-list').addEventListener('click', acaoAmigos);
    document.querySelectorAll('.amigos-aba').forEach(function(b){b.addEventListener('click',function(){window._amigosAba=b.getAttribute('data-amigos-aba');renderAmigos();});});"""
try:
    js=open(JS,encoding='utf-8').read()
    html=open(HTML,encoding='utf-8').read()
    css=open(CSS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'data-amigos-aba' in html:
    print('PATCH-129 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2,'html'),('B',B1,B2,'css'),('C',C1,C2,'js'),('D',D1,D2,'js')]
conteudo={'js':js,'html':html,'css':css}
ck=[(n,conteudo[t].count(a)) for n,a,b,t in pares]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in [JS,HTML,CSS]:
    shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
for n,a,b,t in pares:conteudo[t]=conteudo[t].replace(a,b)
open(JS,'w',encoding='utf-8').write(conteudo['js'])
open(HTML,'w',encoding='utf-8').write(conteudo['html'])
open(CSS,'w',encoding='utf-8').write(conteudo['css'])
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in [JS,HTML,CSS]:shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-129 aplicado. node --check: OK')
print('script.js linhas:',len(conteudo['js'].splitlines()))
