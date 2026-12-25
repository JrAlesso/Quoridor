# PATCH-180: Notificacao tempo real
# Bolinha no instante, bolinha no amigo na lista e
# marcar lido ao abrir o chat. Exige o patch-179.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      function marcarLido(){"""
A2="""      window._marcarNotifLido=function(){marcarLido();};
      function marcarLido(){"""
B1="""          var promessas=amigos.map(function(a){"""
B2="""          window._ouvindoChat=window._ouvindoChat||{};
          amigos.forEach(function(a){
            if(window._ouvindoChat[a.id])return;
            window._ouvindoChat[a.id]=db.collection('conversas').doc(a.id).collection('mensagens').orderBy('em','desc').limit(1).onSnapshot(function(){buscar();},function(){});
          });
          var promessas=amigos.map(function(a){"""
C1="""      function desenharSino(){var b=document.getElementById('sino-bolinha');if(!b)return;var n=window._notifs.length;b.style.display=n?'block':'none';b.textContent=n>9?'9+':n;}"""
C2="""      function desenharSino(){var b=document.getElementById('sino-bolinha');if(!b)return;var n=window._notifs.length;b.style.display=n?'block':'none';b.textContent=n>9?'9+':n;document.querySelectorAll('[data-acao="chat"]').forEach(function(btn){var tem=window._notifs.some(function(x){return x.uid===btn.getAttribute('data-uid');});btn.style.position='relative';var dot=btn.querySelector('.chat-bolinha');if(tem&&!dot){dot=document.createElement('span');dot.className='chat-bolinha';dot.style.cssText='position:absolute;top:-4px;right:-4px;width:10px;height:10px;border-radius:50%;background:#e53935;border:2px solid #1a1410';btn.appendChild(dot);}if(!tem&&dot)dot.remove();});}"""
D1="""    function abrirChatAmigo(amigoUid,nome){"""
D2="""    function abrirChatAmigo(amigoUid,nome){
      if(window._marcarNotifLido)window._marcarNotifLido();"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '_ouvindoChat' in js:
    print('PATCH-180 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-180 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
