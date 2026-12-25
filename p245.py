# PATCH-245: Limpar chat apaga do banco pros dois
# Decisao Alessandro 2026-12-24: substitui limpar-so-pra-quem-limpa.
# Precisa das regras fase3 publicadas (delete de mensagens so membro).
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""                window.confirmarAcaoJogo('Limpar conversa?','As mensagens somem só pra você e nunca voltam. O amigo continua vendo a conversa dele.','Limpar',function(){
                  var agora=Date.now();
                  try{localStorage.setItem('quoridor_chat_limpo_'+convId,String(agora));}catch(e){}
                  window._chatLimpoBanco=agora;
                  var dados={chatLimpo:{}};dados.chatLimpo[convId]=agora;
                  db.collection('users').doc(meuUid).set(dados,{merge:true}).catch(function(){});
                  lista.innerHTML='<div class="chat-vazio">Conversa limpa. Manda um oi! 👋</div>';
                });"""
A2="""                window.confirmarAcaoJogo('Limpar conversa?','Apaga TODAS as mensagens do banco de dados, pra você e pro amigo, pra sempre. Não tem volta. Isso também libera espaço no servidor.','Apagar pros dois',function(){
                  var agora=Date.now();
                  try{localStorage.setItem('quoridor_chat_limpo_'+convId,String(agora));}catch(e){}
                  window._chatLimpoBanco=agora;
                  var dados={chatLimpo:{}};dados.chatLimpo[convId]=agora;
                  db.collection('users').doc(meuUid).set(dados,{merge:true}).catch(function(){});
                  lista.innerHTML='<div class="chat-vazio">Apagando do banco...</div>';
                  var apagarLote245=function(){
                    return db.collection('conversas').doc(convId).collection('mensagens').limit(500).get().then(function(s){
                      if(s.empty)return null;
                      var lote=db.batch();
                      s.forEach(function(d){lote.delete(d.ref);});
                      return lote.commit().then(function(){
                        if(s.size>=500)return apagarLote245();
                        return null;
                      });
                    });
                  };
                  apagarLote245().then(function(){
                    lista.innerHTML='<div class="chat-vazio">Conversa apagada do banco. Manda um oi! 👋</div>';
                    if(typeof avisoDesafio==='function')avisoDesafio('Conversa apagada do banco pros dois.');
                  }).catch(function(){
                    lista.innerHTML='<div class="chat-vazio">Não foi possível apagar do banco. Confira se as regras novas foram publicadas.</div>';
                  });
                });"""
js=open(JS,encoding='utf-8').read()
if 'apagarLote245' in js:
    print('PATCH-245 ja aplicado. Nada foi alterado.');sys.exit(0)
print('A:',js.count(A1))
if js.count(A1)!=1:
    print('ERRO: ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
novo=js.replace(A1,A2)
open(JS,'w',encoding='utf-8').write(novo)
if subprocess.run(['node','--check',JS]).returncode!=0:
    shutil.copy2(JS+'.bak_'+ts,JS);print('ERRO sintaxe, restaurado');sys.exit(1)
print('PATCH-245 aplicado. node --check: OK')
print('script.js linhas:',len(novo.splitlines()))
