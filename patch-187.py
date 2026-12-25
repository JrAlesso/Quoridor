# PATCH-187: Silenciar barra o envio
# Quem foi silenciado nao envia e ve o sino silenciado
# no chat. Exige o patch-186.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""              }else if(acao==='silenciar'){
                try{if(silenciado)localStorage.removeItem('quoridor_chat_silencio_'+amigoUid);else localStorage.setItem('quoridor_chat_silencio_'+amigoUid,'1');}catch(e){}
                avisoDesafio(silenciado?'Silêncio removido.':'Amigo silenciado.');
                titulo.textContent='💬 '+(nome||'Amigo')+(silenciado?'':' 🔕');"""
A2="""              }else if(acao==='silenciar'){
                try{if(silenciado)localStorage.removeItem('quoridor_chat_silencio_'+amigoUid);else localStorage.setItem('quoridor_chat_silencio_'+amigoUid,'1');}catch(e){}
                db.collection('amizades').doc(convId).update({silenciadoPor:silenciado?firebase.firestore.FieldValue.arrayRemove(meuUid):firebase.firestore.FieldValue.arrayUnion(meuUid)}).catch(function(){});
                avisoDesafio(silenciado?'Silêncio removido.':'Amigo silenciado.');
                titulo.textContent='💬 '+(nome||'Amigo')+(silenciado?'':' 🔕');"""
B1="""        var _silTitulo=false;try{_silTitulo=localStorage.getItem('quoridor_chat_silencio_'+amigoUid)==='1';}catch(e){}
        titulo.textContent='💬 '+(nome||'Amigo')+(_silTitulo?' 🔕':'');"""
B2="""        var _silTitulo=false;try{_silTitulo=localStorage.getItem('quoridor_chat_silencio_'+amigoUid)==='1';}catch(e){}
        var _fuiSilenciado=(a.silenciadoPor||[]).indexOf(amigoUid)>=0;
        titulo.textContent='💬 '+(nome||'Amigo')+((_silTitulo||_fuiSilenciado)?' 🔕':'');
        if(_fuiSilenciado){input.disabled=true;input.placeholder='Você foi silenciado nesta conversa 🔕';}
        else{input.disabled=false;input.placeholder='Escreva uma mensagem...';}"""
C1="""        if(a.status!=='aceita'){avisoDesafio('Só amigos podem conversar no chat privado.');return null;}
        return db.collection('conversas').doc(chat.convId).collection('mensagens').add({de:meuUid,texto:texto,em:Date.now()});"""
C2="""        if(a.status!=='aceita'){avisoDesafio('Só amigos podem conversar no chat privado.');return null;}
        if((a.silenciadoPor||[]).indexOf(chat.uid)>=0){avisoDesafio('Você foi silenciado nesta conversa 🔕');return null;}
        return db.collection('conversas').doc(chat.convId).collection('mensagens').add({de:meuUid,texto:texto,em:Date.now()});"""
D1="""          window._chatOff=ref.collection('mensagens').orderBy('em').limitToLast(50).onSnapshot(function(s){"""
D2="""          if(window._chatSilencioOff)window._chatSilencioOff();
          window._chatSilencioOff=db.collection('amizades').doc(convId).onSnapshot(function(d){
            if(geracao!==window._chatGeracao)return;
            var aa=d.exists?(d.data()||{}):{};
            var fui=(aa.silenciadoPor||[]).indexOf(amigoUid)>=0;
            var euSil=false;try{euSil=localStorage.getItem('quoridor_chat_silencio_'+amigoUid)==='1';}catch(e){}
            titulo.textContent='💬 '+(nome||'Amigo')+((euSil||fui)?' 🔕':'');
            input.disabled=fui;
            input.placeholder=fui?'Você foi silenciado nesta conversa 🔕':'Escreva uma mensagem...';
          },function(){});
          window._chatOff=ref.collection('mensagens').orderBy('em').limitToLast(50).onSnapshot(function(s){"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'silenciadoPor' in js:
    print('PATCH-187 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-187 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
