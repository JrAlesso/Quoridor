# PATCH-184: Chat com hora/data e menu tres pontinhos
# Limpar so pra quem limpa. Silenciar, bloquear, perfil
# e desafiar no menu. Exige o patch-183.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""            lista.innerHTML=msgs.length?msgs.map(function(m){return '<div class="chat-msg '+(m.de===meuUid?'eu':'ele')+'">'+escHtml(m.texto)+'</div>';}).join(''):'<div class="chat-vazio">Nenhuma mensagem ainda. Manda um oi! 👋</div>';"""
A2="""            var _limpoEm=0;try{_limpoEm=Number(localStorage.getItem('quoridor_chat_limpo_'+convId)||0);}catch(e){}
            msgs=msgs.filter(function(m){return (m.em||0)>_limpoEm;});
            var _diaAtual='';
            lista.innerHTML=msgs.length?msgs.map(function(m){
              var d=new Date(m.em||Date.now());
              var dia=d.toLocaleDateString('pt-BR');
              var hoje=new Date().toLocaleDateString('pt-BR');
              var ontem=new Date(Date.now()-86400000).toLocaleDateString('pt-BR');
              var sep='';
              if(dia!==_diaAtual){_diaAtual=dia;sep='<div style="text-align:center;color:#b8a99a;font-size:12px;margin:10px 0 6px">'+(dia===hoje?'Hoje':dia===ontem?'Ontem':dia)+'</div>';}
              var hora=d.toLocaleTimeString('pt-BR',{hour:'2-digit',minute:'2-digit'});
              return sep+'<div class="chat-msg '+(m.de===meuUid?'eu':'ele')+'">'+escHtml(m.texto)+'<div style="font-size:10px;opacity:0.65;text-align:right;margin-top:2px">'+hora+'</div></div>';
            }).join(''):'<div class="chat-vazio">Nenhuma mensagem ainda. Manda um oi! 👋</div>';"""
B1="""        document.getElementById('chat-amigo-fechar').onclick=fecharChatAmigo;"""
B2="""        document.getElementById('chat-amigo-fechar').onclick=fecharChatAmigo;
        (function(){
          var fechar=document.getElementById('chat-amigo-fechar');
          var menuBtn=document.getElementById('chat-menu-btn');
          if(!menuBtn){
            menuBtn=document.createElement('button');menuBtn.id='chat-menu-btn';menuBtn.textContent='⋮';
            menuBtn.style.cssText='background:none;border:none;color:#f0e6d3;font-size:22px;font-weight:800;cursor:pointer;padding:0 8px;line-height:1';
            fechar.parentNode.insertBefore(menuBtn,fechar);
            var menu=document.createElement('div');menu.id='chat-menu-opcoes';
            menu.style.cssText='position:absolute;top:52px;right:14px;z-index:20;background:#241a12;border:2px solid rgba(212,163,115,0.55);border-radius:12px;padding:6px;display:none;min-width:210px;box-shadow:0 8px 24px rgba(0,0,0,0.5)';
            document.getElementById('chat-amigo-card').style.position='relative';
            document.getElementById('chat-amigo-card').appendChild(menu);
          }
          var menu=document.getElementById('chat-menu-opcoes');
          menuBtn.onclick=function(ev){
            ev.stopPropagation();
            var silenciado=false;try{silenciado=localStorage.getItem('quoridor_chat_silencio_'+amigoUid)==='1';}catch(e){}
            var opcoes=[
              ['limpar','🧹 Limpar conversa'],
              ['silenciar',silenciado?'🔔 Tirar silêncio':'🔕 Silenciar'],
              ['perfil','👤 Ver perfil'],
              ['desafiar','⚔️ Desafiar'],
              ['bloquear','🚫 Bloquear']
            ];
            menu.innerHTML=opcoes.map(function(o){return '<button data-chat-menu="'+o[0]+'" style="display:block;width:100%;text-align:left;background:none;border:none;color:#f0e6d3;padding:11px 12px;border-radius:8px;cursor:pointer;font-size:15px">'+o[1]+'</button>';}).join('');
            menu.style.display=menu.style.display==='block'?'none':'block';
            menu.querySelectorAll('[data-chat-menu]').forEach(function(b){b.onclick=function(){
              menu.style.display='none';
              var acao=b.getAttribute('data-chat-menu');
              if(acao==='limpar'){
                window.confirmarAcaoJogo('Limpar conversa?','As mensagens somem só pra você. O amigo continua vendo a conversa dele.','Limpar',function(){
                  try{localStorage.setItem('quoridor_chat_limpo_'+convId,String(Date.now()));}catch(e){}
                  lista.innerHTML='<div class="chat-vazio">Conversa limpa. Manda um oi! 👋</div>';
                });
              }else if(acao==='silenciar'){
                try{if(silenciado)localStorage.removeItem('quoridor_chat_silencio_'+amigoUid);else localStorage.setItem('quoridor_chat_silencio_'+amigoUid,'1');}catch(e){}
                avisoDesafio(silenciado?'Silêncio removido.':'Amigo silenciado. Sem bolinha dele.');
              }else if(acao==='perfil'){fecharChatAmigo();openInspectRanking(nome);}
              else if(acao==='desafiar'){fecharChatAmigo();desafiarJogador(nome);}
              else if(acao==='bloquear'){
                window.confirmarAcaoJogo('Bloquear jogador?','Vocês deixam de ser amigos e ele não pode te desafiar nem mandar pedido.','Bloquear',function(){
                  var membros=[meuUid,amigoUid].sort();
                  db.collection('amizades').doc(convId).set({membros:membros,de:meuUid,para:amigoUid,deNome:currentUser,paraNome:nome,status:'bloqueada',criadoEm:Date.now()}).then(function(){fecharChatAmigo();avisoDesafio('Jogador bloqueado.');}).catch(function(){avisoDesafio('Não foi possível bloquear.');});
                });
              }
            };});
          };
          document.addEventListener('click',function(){menu.style.display='none';});
        })();"""
C1="""              ms.forEach(function(m){var v=m.data()||{};var chatAberto=window._chatAmigo&&window._chatAmigo.uid===outroUid;if(v.de!==meuUid&&v.em>desde&&!chatAberto)novas.push({tipo:'mensagem',uid:outroUid,nome:outroNome,texto:v.texto,em:v.em});});"""
C2="""              var silenciado=false;try{silenciado=localStorage.getItem('quoridor_chat_silencio_'+outroUid)==='1';}catch(e){}
              ms.forEach(function(m){var v=m.data()||{};var chatAberto=window._chatAmigo&&window._chatAmigo.uid===outroUid;if(v.de!==meuUid&&v.em>desde&&!chatAberto&&!silenciado)novas.push({tipo:'mensagem',uid:outroUid,nome:outroNome,texto:v.texto,em:v.em});});"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'chat-menu-btn' in js:
    print('PATCH-184 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-184 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
