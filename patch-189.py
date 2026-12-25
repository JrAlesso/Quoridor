# PATCH-189: Limpar apaga do banco
# Mensagens apagadas de verdade, nunca voltam.
# Exige o patch-188 e regra de delete nas mensagens.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""                window.confirmarAcaoJogo('Limpar conversa?','As mensagens somem só pra você. O amigo continua vendo a conversa dele.','Limpar',function(){
                  try{localStorage.setItem('quoridor_chat_limpo_'+convId,String(Date.now()));}catch(e){}
                  lista.innerHTML='<div class="chat-vazio">Conversa limpa. Manda um oi! 👋</div>';
                });"""
A2="""                window.confirmarAcaoJogo('Limpar conversa?','Todas as mensagens serão apagadas de verdade e nunca voltam.','Limpar',function(){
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
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'apagarLote' in js:
    print('PATCH-189 ja aplicado. Nada foi alterado.');sys.exit(0)
print('A:',js.count(A1))
if js.count(A1)!=1:
    print('ERRO: o ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(A1,A2)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-189 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
