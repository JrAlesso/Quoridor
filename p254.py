# PATCH-254: Reverte 253, sino volta ao comportamento anterior
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
pares=[('      if(window._marcarNotifLido)window._marcarNotifLido(amigoUid);', '      if(window._marcarNotifLido)window._marcarNotifLido();'), ("      window._marcarNotifLido=function(uid){marcarLido(uid);};\n      function leituraConv(uid){var g=leitura();try{return Math.max(g,Number(localStorage.getItem('quoridor_notif_leitura_'+(currentUser||'')+'_'+uid)||0));}catch(e){return g;}}\n      function marcarLido(uid){if(uid){try{localStorage.setItem('quoridor_notif_leitura_'+(currentUser||'')+'_'+uid,String(Date.now()));}catch(e){}window._notifs=window._notifs.filter(function(n){return n.uid!==uid;});}else{try{localStorage.setItem('quoridor_notif_leitura_'+(currentUser||''),String(Date.now()));}catch(e){}window._notifs=[];}desenharSino();}", "      window._marcarNotifLido=function(){marcarLido();};\n      function marcarLido(){try{localStorage.setItem('quoridor_notif_leitura_'+(currentUser||''),String(Date.now()));}catch(e){}window._notifs=[];desenharSino();}"), ('          window._ouvindoChat=window._ouvindoChat||{};\n          Object.keys(window._ouvindoChat).forEach(function(id){if(!amigos.some(function(a){return a.id===id;})){try{window._ouvindoChat[id]();}catch(e){}delete window._ouvindoChat[id];}});', '          var desde=leitura()||(Date.now()-7*86400000);\n          window._ouvindoChat=window._ouvindoChat||{};'), ("            var desde=leituraConv(outroUid)||(Date.now()-7*86400000);\n            return db.collection('conversas').doc(a.id).collection('mensagens').where('em','>',desde).orderBy('em','desc').limit(50).get().then(function(ms){", "            return db.collection('conversas').doc(a.id).collection('mensagens').orderBy('em','desc').limit(50).get().then(function(ms){"), ('      setInterval(buscar,30000);setTimeout(buscar,300);', '      setInterval(buscar,5000);setTimeout(buscar,300);')]
js=open(JS,encoding='utf-8').read()
if 'leituraConv' not in js:
    print('PATCH-254: 253 nao esta aplicado, nada a reverter.');sys.exit(0)
for i,(a,b) in enumerate(pares): print(chr(65+i)+':',js.count(a))
if not all(js.count(a)==1 for a,b in pares):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for a,b in pares: js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    shutil.copy2(JS+'.bak_'+ts,JS);print('ERRO sintaxe, restaurado');sys.exit(1)
print('PATCH-254 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
