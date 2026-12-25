# PATCH-253: Sino sem varredura + leitura por conversa
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="      if(window._marcarNotifLido)window._marcarNotifLido();"
A2="      if(window._marcarNotifLido)window._marcarNotifLido(amigoUid);"
B1="""      window._marcarNotifLido=function(){marcarLido();};
      function marcarLido(){try{localStorage.setItem('quoridor_notif_leitura_'+(currentUser||''),String(Date.now()));}catch(e){}window._notifs=[];desenharSino();}"""
B2="""      window._marcarNotifLido=function(uid){marcarLido(uid);};
      function leituraConv(uid){var g=leitura();try{return Math.max(g,Number(localStorage.getItem('quoridor_notif_leitura_'+(currentUser||'')+'_'+uid)||0));}catch(e){return g;}}
      function marcarLido(uid){if(uid){try{localStorage.setItem('quoridor_notif_leitura_'+(currentUser||'')+'_'+uid,String(Date.now()));}catch(e){}window._notifs=window._notifs.filter(function(n){return n.uid!==uid;});}else{try{localStorage.setItem('quoridor_notif_leitura_'+(currentUser||''),String(Date.now()));}catch(e){}window._notifs=[];}desenharSino();}"""
C1="""          var desde=leitura()||(Date.now()-7*86400000);
          window._ouvindoChat=window._ouvindoChat||{};"""
C2="""          window._ouvindoChat=window._ouvindoChat||{};
          Object.keys(window._ouvindoChat).forEach(function(id){if(!amigos.some(function(a){return a.id===id;})){try{window._ouvindoChat[id]();}catch(e){}delete window._ouvindoChat[id];}});"""
D1="""            return db.collection('conversas').doc(a.id).collection('mensagens').orderBy('em','desc').limit(50).get().then(function(ms){"""
D2="""            var desde=leituraConv(outroUid)||(Date.now()-7*86400000);
            return db.collection('conversas').doc(a.id).collection('mensagens').where('em','>',desde).orderBy('em','desc').limit(50).get().then(function(ms){"""
E1="      setInterval(buscar,5000);setTimeout(buscar,300);"
E2="      setInterval(buscar,30000);setTimeout(buscar,300);"
js=open(JS,encoding='utf-8').read()
if 'leituraConv' in js:
    print('PATCH-253 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2)]
for n,a,b in pares: print(n+':',js.count(a))
if not all(js.count(a)==1 for n,a,b in pares):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares: js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    shutil.copy2(JS+'.bak_'+ts,JS);print('ERRO sintaxe, restaurado');sys.exit(1)
print('PATCH-253 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
