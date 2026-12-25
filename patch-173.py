# PATCH-173: Chat privado entre amigos
# Botao de conversa na linha do amigo, card proprio com
# as ultimas 50 mensagens ao vivo. So amigo aceito abre
# e envia; bloqueado e nao amigo ficam de fora.
# Exige os patches 136 e 139 e as regras novas do
# Firestore (bloco conversas) publicadas antes do teste.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
HTML=os.path.join(R,'public','index.html')
CSS=os.path.join(R,'public','style.css')
A1="""id="amigos-confirmar-remover">Remover</button></div></div></div>"""
A2="""id="amigos-confirmar-remover">Remover</button></div></div></div>
  <div id="chat-amigo-overlay"><div id="chat-amigo-card"><h2><span id="chat-amigo-titulo">💬 Chat</span><button class="close-btn" id="chat-amigo-fechar">✕</button></h2><div id="chat-amigo-lista"></div><div class="chat-amigo-envio"><input id="chat-amigo-input" type="text" placeholder="Escreva uma mensagem..." maxlength="300" autocomplete="off"><button id="chat-amigo-enviar">Enviar</button></div></div></div>"""
B1="""#amigos-overlay,#amigos-confirmar-overlay,#skins-overlay"""
B2="""#amigos-overlay,#amigos-confirmar-overlay,#chat-amigo-overlay,#skins-overlay"""
C1="""#amigos-overlay.show,#amigos-confirmar-overlay.show,#skins-overlay.show"""
C2="""#amigos-overlay.show,#amigos-confirmar-overlay.show,#chat-amigo-overlay.show,#skins-overlay.show"""
D1="""#amigos-card,#amigos-confirmar-card,#skins-card"""
D2="""#amigos-card,#amigos-confirmar-card,#chat-amigo-card,#skins-card"""
E1="""    #btn-close-amigos{margin-top:14px;"""
E2="""    #chat-amigo-overlay{z-index:1004}
    #chat-amigo-card{max-width:420px;height:min(560px,80vh)}
    #chat-amigo-card h2{color:#d4a373;font-size:16px;display:flex;align-items:center;justify-content:space-between;margin-bottom:12px}
    #chat-amigo-fechar{background:none;border:none;color:#b8a99a;font-size:20px;cursor:pointer}
    #chat-amigo-lista{flex:1;overflow-y:auto;display:flex;flex-direction:column;gap:8px;padding:4px 2px}
    .chat-vazio{color:#b8a99a;text-align:center;padding:20px 6px;font-size:14px}
    .chat-msg{max-width:80%;padding:9px 12px;border-radius:14px;font-size:14px;line-height:1.4;word-break:break-word;white-space:pre-wrap}
    .chat-msg.eu{align-self:flex-end;background:rgba(255,215,0,0.18);border:1px solid rgba(255,215,0,0.45);color:#f0e6d3;border-bottom-right-radius:4px}
    .chat-msg.ele{align-self:flex-start;background:rgba(255,215,140,0.07);border:1px solid rgba(255,215,140,0.18);color:#f0e6d3;border-bottom-left-radius:4px}
    .chat-amigo-envio{display:flex;gap:8px;margin-top:12px}
    #chat-amigo-input{flex:1;min-width:0;background:rgba(255,215,140,0.08);border:1px solid rgba(212,163,115,0.35);border-radius:12px;color:#f0e6d3;font-size:15px;padding:12px;outline:none;box-sizing:border-box}
    #chat-amigo-input:focus{border-color:#d4a373}
    #chat-amigo-input::placeholder{color:#b8a99a}
    #chat-amigo-enviar{background:#ffd700;border:none;color:#1a1410;border-radius:12px;padding:12px 16px;font-weight:900;cursor:pointer}
    #chat-amigo-enviar:disabled{opacity:0.6;cursor:default}
    #btn-close-amigos{margin-top:14px;"""
F1="""tipo==='amigo'?'<button class="amigo-btn" data-acao="desafiar\""""
F2="""tipo==='amigo'?'<button class="amigo-btn" data-acao="chat" data-uid="'+escHtml(o.uid)+'" data-nome="'+escHtml(o.nome)+'">💬</button><button class="amigo-btn" data-acao="desafiar\""""
G1="""if(acao==='desafiar'){closeAmigos();desafiarJogador(nome);return;}"""
G2="""if(acao==='chat'){abrirChatAmigo(b.getAttribute('data-uid'),nome);return;}if(acao==='desafiar'){closeAmigos();desafiarJogador(nome);return;}"""
H1="""    function acaoAmigos(ev){"""
H2="""    function meuUidChat(){try{var u=firebase.auth().currentUser;return u&&u.uid?u.uid:null;}catch(e){return null;}}
    function fecharChatAmigo(){window._chatGeracao=(window._chatGeracao||0)+1;if(window._chatOff){window._chatOff();window._chatOff=null;}window._chatAmigo=null;var ov=document.getElementById('chat-amigo-overlay');if(ov)ov.classList.remove('show');}
    function abrirChatAmigo(amigoUid,nome){
      var meuUid=meuUidChat();
      if(!meuUid){avisoDesafio('Esta aba não é a dona do login. Use uma aba anônima pra segunda conta.');return;}
      if(!amigoUid||amigoUid===meuUid)return;
      fecharChatAmigo();
      var geracao=window._chatGeracao;
      var convId=amizadeId(meuUid,amigoUid);
      db.collection('amizades').doc(convId).get().then(function(d){
        if(geracao!==window._chatGeracao)return null;
        var a=d.exists?(d.data()||{}):{};
        if(a.status!=='aceita'){avisoDesafio('Só amigos podem conversar no chat privado.');return null;}
        window._chatAmigo={uid:amigoUid,nome:nome||'Amigo',meuUid:meuUid,convId:convId};
        var ov=document.getElementById('chat-amigo-overlay');
        var titulo=document.getElementById('chat-amigo-titulo');
        var lista=document.getElementById('chat-amigo-lista');
        var input=document.getElementById('chat-amigo-input');
        if(!ov||!titulo||!lista||!input)return null;
        titulo.textContent='💬 '+(nome||'Amigo');
        lista.innerHTML='<div class="chat-vazio">Carregando...</div>';
        input.value='';
        ov.classList.add('show');
        document.getElementById('chat-amigo-fechar').onclick=fecharChatAmigo;
        document.getElementById('chat-amigo-enviar').onclick=enviarMensagemChat;
        input.onkeydown=function(ev){if(ev.key==='Enter'){ev.preventDefault();enviarMensagemChat();}};
        var ref=db.collection('conversas').doc(convId);
        return ref.get().then(function(cd){
          if(geracao!==window._chatGeracao)return null;
          if(cd.exists)return null;
          return ref.set({membros:[meuUid,amigoUid].sort()});
        }).then(function(){
          if(geracao!==window._chatGeracao)return;
          if(window._chatOff){window._chatOff();window._chatOff=null;}
          window._chatOff=ref.collection('mensagens').orderBy('em').limitToLast(50).onSnapshot(function(s){
            if(geracao!==window._chatGeracao)return;
            var msgs=[];s.forEach(function(m){msgs.push(m.data()||{});});
            msgs.sort(function(x,y){return (x.em||0)-(y.em||0);});
            lista.innerHTML=msgs.length?msgs.map(function(m){return '<div class="chat-msg '+(m.de===meuUid?'eu':'ele')+'">'+escHtml(m.texto)+'</div>';}).join(''):'<div class="chat-vazio">Nenhuma mensagem ainda. Manda um oi! 👋</div>';
            lista.scrollTop=lista.scrollHeight;
          },function(){
            if(geracao!==window._chatGeracao)return;
            lista.innerHTML='<div class="chat-vazio">Não foi possível carregar as mensagens.</div>';
          });
          input.focus();
        });
      }).catch(function(){
        if(geracao!==window._chatGeracao)return;
        fecharChatAmigo();
        avisoDesafio('Não foi possível abrir o chat. Confira se as regras do chat foram publicadas.');
      });
    }
    function enviarMensagemChat(){
      var chat=window._chatAmigo;if(!chat)return;
      var meuUid=meuUidChat();
      if(!meuUid||meuUid!==chat.meuUid){avisoDesafio('Esta aba não é a dona do login. Use uma aba anônima pra segunda conta.');return;}
      var input=document.getElementById('chat-amigo-input');
      var btn=document.getElementById('chat-amigo-enviar');
      if(!input||!btn||btn.disabled)return;
      var texto=input.value.trim();
      if(!texto)return;
      if(texto.length>300){avisoDesafio('Mensagem muito longa: no máximo 300 caracteres.');return;}
      btn.disabled=true;
      db.collection('amizades').doc(chat.convId).get().then(function(d){
        var a=d.exists?(d.data()||{}):{};
        if(a.status!=='aceita'){avisoDesafio('Só amigos podem conversar no chat privado.');return null;}
        return db.collection('conversas').doc(chat.convId).collection('mensagens').add({de:meuUid,texto:texto,em:Date.now()});
      }).then(function(r){
        if(r){input.value='';input.focus();}
      }).catch(function(){
        avisoDesafio('Não foi possível enviar a mensagem.');
      }).then(function(){btn.disabled=false;});
    }
    function acaoAmigos(ev){"""
try:
    js=open(JS,encoding='utf-8').read()
    html=open(HTML,encoding='utf-8').read()
    css=open(CSS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function abrirChatAmigo(amigoUid,nome){' in js:
    print('PATCH-173 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2,'html'),('B',B1,B2,'css'),('C',C1,C2,'css'),('D',D1,D2,'css'),('E',E1,E2,'css'),('F',F1,F2,'js'),('G',G1,G2,'js'),('H',H1,H2,'js')]
conteudo={'js':js,'html':html,'css':css}
ck=[]
for n,a,b,t in pares:
    c=conteudo[t].count(a)
    ck.append((n,c))
    print(n+':',c)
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
print('PATCH-173 aplicado. node --check: OK')
print('script.js linhas:',len(conteudo['js'].splitlines()))
