# PATCH-190: Limpar so pra quem limpa, gravado no banco
# Nunca volta pra quem limpou, nem readicionando amigo
# nem trocando de aparelho. Amigo mantem a conversa.
# Exige o patch-189.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""                window.confirmarAcaoJogo('Limpar conversa?','Todas as mensagens serão apagadas de verdade e nunca voltam.','Limpar',function(){
                  try{localStorage.setItem('quoridor_chat_limpo_'+convId,String(Date.now()));}catch(e){}
                  lista.innerHTML='<div class="chat-vazio">Apagando...</div>';
                  var col=db.collection('conversas').doc(convId).collection('mensagens');
                  function apagarLote(){
                    col.limit(100).get().then(function(s){
                      if(s.empty){lista.innerHTML='<div class="chat-vazio">Conversa limpa. Manda um oi! 👋</div>';return;}
                      var batch=db.batch();
                      s.forEach(function(d){batch.delete(d.ref);});
                      batch.commit().then(apagarLote).catch(function(){avisoDesafio('Não foi possível apagar tudo. Confira as regras.');});
                    }).catch(function(){avisoDesafio('Não foi possível apagar. Confira as regras.');});
                  }
                  apagarLote();
                });"""
A2="""                window.confirmarAcaoJogo('Limpar conversa?','As mensagens somem só pra você e nunca voltam. O amigo continua vendo a conversa dele.','Limpar',function(){
                  var agora=Date.now();
                  try{localStorage.setItem('quoridor_chat_limpo_'+convId,String(agora));}catch(e){}
                  window._chatLimpoBanco=agora;
                  var dados={chatLimpo:{}};dados.chatLimpo[convId]=agora;
                  db.collection('users').doc(meuUid).set(dados,{merge:true}).catch(function(){});
                  lista.innerHTML='<div class="chat-vazio">Conversa limpa. Manda um oi! 👋</div>';
                });"""
B1="""          window._chatOff=ref.collection('mensagens').orderBy('em').limitToLast(50).onSnapshot(function(s){"""
B2="""          window._chatLimpoBanco=0;
          window._chatRender=function(s){
            window._chatUltimoSnap=s;"""
D1="""          },function(){
            if(geracao!==window._chatGeracao)return;
            lista.innerHTML='<div class="chat-vazio">Não foi possível carregar as mensagens.</div>';
          });
          input.focus();"""
D2="""          };
          db.collection('users').doc(meuUid).get().then(function(d){
            if(geracao!==window._chatGeracao)return;
            var u=d.exists?(d.data()||{}):{};
            window._chatLimpoBanco=Number((u.chatLimpo||{})[convId]||0);
            if(window._chatUltimoSnap)window._chatRender(window._chatUltimoSnap);
          }).catch(function(){});
          window._chatOff=ref.collection('mensagens').orderBy('em').limitToLast(50).onSnapshot(window._chatRender,function(){
            if(geracao!==window._chatGeracao)return;
            lista.innerHTML='<div class="chat-vazio">Não foi possível carregar as mensagens.</div>';
          });
          input.focus();"""
C1="""            var _limpoEm=0;try{_limpoEm=Number(localStorage.getItem('quoridor_chat_limpo_'+convId)||0);}catch(e){}"""
C2="""            var _limpoEm=0;try{_limpoEm=Number(localStorage.getItem('quoridor_chat_limpo_'+convId)||0);}catch(e){}
            _limpoEm=Math.max(_limpoEm,window._chatLimpoBanco||0);"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '_chatLimpoBanco' in js:
    print('PATCH-190 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-190 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
