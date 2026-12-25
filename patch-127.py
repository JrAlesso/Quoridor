# PATCH-127: Amigos passo 2 - aviso de pedido recebido
# Bolinha vermelha com a quantidade no card Amigos do menu
# quando ha pedido esperando, e aviso na tela quando um
# pedido novo chega com o jogador online.
# Exige o patch-126.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
HTML=os.path.join(R,'public','index.html')
CSS=os.path.join(R,'public','style.css')
A1="""<div class="modo-btn" id="btn-amigos"><span class="icon">👥</span><div class="info"><div class="title">Amigos</div></div><span class="arrow"></span></div>"""
A2="""<div class="modo-btn" id="btn-amigos"><span class="icon">👥</span><div class="info"><div class="title">Amigos</div></div><span id="amigos-badge" style="display:none"></span><span class="arrow"></span></div>"""
B1="""    #btn-close-amigos{margin-top:14px;background:rgba(255,215,140,0.12);border:1px solid rgba(255,215,0,0.45);color:#ffd700;border-radius:12px;padding:12px;font-weight:bold;cursor:pointer}"""
B2="""    #btn-close-amigos{margin-top:14px;background:rgba(255,215,140,0.12);border:1px solid rgba(255,215,0,0.45);color:#ffd700;border-radius:12px;padding:12px;font-weight:bold;cursor:pointer}
    #amigos-badge{background:#e94560;color:#fff;font-size:12px;font-weight:900;min-width:22px;height:22px;line-height:22px;text-align:center;border-radius:11px;padding:0 6px;box-shadow:0 0 8px rgba(233,69,96,0.7)}"""
C1="""    vigiaDesafios();"""
C2="""    vigiaDesafios();
    function vigiaAmigos(){
      if(window._vigiaAmigosTimer)return;
      window._vigiaAmigosTimer=setInterval(function(){
        var uid=window.currentUserId||null;
        if(uid&&uid===window._vigiaAmigosQuem)return;
        if(window._vigiaAmigosOff){try{window._vigiaAmigosOff();}catch(e){}window._vigiaAmigosOff=null;}
        window._vigiaAmigosQuem=uid;window._pedidosAmigosVistos={};
        var badge=document.getElementById('amigos-badge');if(badge)badge.style.display='none';
        if(!uid)return;
        var primeira=true;
        window._vigiaAmigosOff=db.collection('amizades').where('membros','array-contains',uid).onSnapshot(function(snap){
          var pendentes=[];
          snap.forEach(function(d){var a=d.data()||{};if(a.status==='pendente'&&a.para===uid)pendentes.push({id:d.id,deNome:a.deNome});});
          var b=document.getElementById('amigos-badge');
          if(b){b.textContent=pendentes.length>9?'9+':String(pendentes.length);b.style.display=pendentes.length?'inline-block':'none';}
          pendentes.forEach(function(p){
            if(window._pedidosAmigosVistos[p.id])return;
            window._pedidosAmigosVistos[p.id]=true;
            if(!primeira)avisoDesafio('📩 '+(p.deNome||'Um jogador')+' te enviou um pedido de amizade.');
          });
          primeira=false;
          var ov=document.getElementById('amigos-overlay');
          if(ov&&ov.classList.contains('show'))renderAmigos();
        },function(){window._vigiaAmigosOff=null;window._vigiaAmigosQuem=null;});
      },4000);
    }
    vigiaAmigos();"""
try:
    js=open(JS,encoding='utf-8').read()
    html=open(HTML,encoding='utf-8').read()
    css=open(CSS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function vigiaAmigos(){' in js:
    print('PATCH-127 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2,'html'),('B',B1,B2,'css'),('C',C1,C2,'js')]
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
print('PATCH-127 aplicado. node --check: OK')
print('script.js linhas:',len(conteudo['js'].splitlines()))
