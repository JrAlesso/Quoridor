# PATCH-205: Aba Arena nos Amigos
# Finalista convida amigos; quem nao e finalista ve a
# explicacao profissional. Exige o patch-204.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    document.querySelectorAll('.amigos-aba').forEach(function(b){b.addEventListener('click',function(){window._amigosAba=b.getAttribute('data-amigos-aba');window._amigosForcar=true;renderAmigos();});});"""
A2="""    (function(){
      var abas=document.querySelector('.amigos-abas');
      if(abas&&!document.querySelector('[data-amigos-aba="arena"]')){
        var b=document.createElement('button');
        b.className='amigos-aba';b.setAttribute('data-amigos-aba','arena');b.textContent='🏟️ Arena';
        abas.appendChild(b);
      }
    })();
    document.querySelectorAll('.amigos-aba').forEach(function(b){b.addEventListener('click',function(){window._amigosAba=b.getAttribute('data-amigos-aba');window._amigosForcar=true;renderAmigos();});});"""
B1="""else if(aba==='bloqueados')h=bloqueados.length?bloqueados.map(function(a){return linha(a,'bloqueado');}).join(''):'<div style="color:#b8a99a;padding:6px">Nenhum jogador bloqueado.</div>';"""
B2="""else if(aba==='arena'){h='<div id="amigos-arena-corpo" style="color:#b8a99a;padding:6px">Carregando Arena...</div>';setTimeout(function(){desenharAbaArena(amigos);},0);}else if(aba==='bloqueados')h=bloqueados.length?bloqueados.map(function(a){return linha(a,'bloqueado');}).join(''):'<div style="color:#b8a99a;padding:6px">Nenhum jogador bloqueado.</div>';"""
C1="""    function abrirArena(){"""
C2="""    function desenharAbaArena(amigos){
      var corpo=document.getElementById('amigos-arena-corpo');if(!corpo)return;
      db.collection('config').doc('arena').get().then(function(d){
        var a=d.exists?(d.data()||{}):{};
        var sou1=typeof currentUser!=='undefined'&&currentUser&&a.finalista1===currentUser;
        var sou2=typeof currentUser!=='undefined'&&currentUser&&a.finalista2===currentUser;
        if(!sou1&&!sou2){
          corpo.innerHTML='<div style="text-align:center;padding:14px 8px"><div style="font-size:40px">🏟️</div><div style="color:#ffd700;font-weight:bold;font-size:16px;margin:8px 0">Arena da Temporada</div><div style="color:#b8a99a;font-size:13px;line-height:1.5">Ao fim de cada temporada de 3 meses, os <b style="color:#f0e6d3">2 primeiros da Classificação</b> batalham na Arena pelo troféu, melhor de 3, com torcida ao vivo.<br><br>Cada finalista convida até <b style="color:#f0e6d3">10 amigos</b> pra arquibancada dele — é aqui, nesta aba, que a lista de convites aparece pra quem é finalista.<br><br>Não é finalista? Um dia antes da temporada acabar, <b style="color:#f0e6d3">20 jogadores</b> podem agendar presença na plateia extra pela tela da Arena.</div></div>';
          return;
        }
        var minha=sou1?'torcida1':'torcida2';
        var convidados=a[minha]||[];
        var nomes=amigos.map(function(am){var o=outroNomeArena(am);return o;}).filter(Boolean);
        corpo.innerHTML='<div style="color:#ffd700;font-weight:bold;margin-bottom:4px">🎟️ Seus convidados ('+convidados.length+'/10)</div><div style="color:#b8a99a;font-size:12px;margin-bottom:10px">Toca num amigo pra convidar ou tirar da tua arquibancada na final.</div>'+(nomes.length?nomes.map(function(nome){
          var dentro=convidados.indexOf(nome)>=0;
          return '<button data-convidar-aba="'+escHtml(nome)+'" style="display:block;width:100%;text-align:left;margin-bottom:8px;padding:12px;border-radius:10px;border:1px solid rgba(212,163,115,0.4);background:'+(dentro?'rgba(76,175,80,0.18)':'rgba(255,255,255,0.04)')+';color:#f0e6d3;cursor:pointer;font-size:15px">'+(dentro?'✅ ':'🎟️ ')+escHtml(nome)+'</button>';
        }).join(''):'<div style="color:#b8a99a;padding:6px">Você ainda não tem amigos pra convidar.</div>');
        corpo.querySelectorAll('[data-convidar-aba]').forEach(function(b){
          b.onclick=function(){
            var nome=b.getAttribute('data-convidar-aba');
            db.collection('config').doc('arena').get().then(function(dd){
              var aa=dd.exists?(dd.data()||{}):{};
              var atual=(aa[minha]||[]).slice();
              if(atual.indexOf(nome)>=0)atual=atual.filter(function(n){return n!==nome;});
              else{
                if(atual.length>=10){window.avisoJogo('Arquibancada cheia: máximo de 10 convidados.');return;}
                atual.push(nome);
              }
              var dados={};dados[minha]=atual;
              return db.collection('config').doc('arena').set(dados,{merge:true}).then(function(){desenharAbaArena(amigos);});
            }).catch(function(){window.avisoJogo('Não foi possível convidar.');});
          };
        });
      }).catch(function(){corpo.innerHTML='<div style="color:#b8a99a;padding:6px">Não foi possível carregar a Arena.</div>';});
    }
    function outroNomeArena(a){
      var meuUid=(typeof meuUidAmigos==='function')?meuUidAmigos():null;
      return a.de===meuUid?a.paraNome:a.deNome;
    }
    function abrirArena(){"""
D1="""b.textContent=(t==='amigos'?'Amigos ('+amigos.length+')':t==='recebidos'?'Recebidos ('+pedidos.length+')':t==='bloqueados'?'Bloqueados ('+bloqueados.length+')':'Enviados ('+enviados.length+')');"""
D2="""b.textContent=(t==='amigos'?'Amigos ('+amigos.length+')':t==='recebidos'?'Recebidos ('+pedidos.length+')':t==='bloqueados'?'Bloqueados ('+bloqueados.length+')':t==='arena'?'🏟️ Arena':'Enviados ('+enviados.length+')');"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'desenharAbaArena' in js:
    print('PATCH-205 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-205 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
