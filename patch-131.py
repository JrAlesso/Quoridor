# PATCH-131: Amigos em tempo real
# A tela escuta as amizades ao vivo: enviou o pedido, ja
# aparece em Enviados; recebeu, ja aparece em Recebidos,
# sem fechar e abrir o card. Exige o patch-130.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""l.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">Carregando...</div>';db.collection('amizades').where('membros','array-contains',meuUid).get().then(function(s){"""
A2="""if(window._amigosOff&&window._amigosUid===meuUid&&!window._amigosForcar)return;window._amigosForcar=false;l.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">Carregando...</div>';if(window._amigosOff){window._amigosOff();window._amigosOff=null;}window._amigosUid=meuUid;window._amigosOff=db.collection('amizades').where('membros','array-contains',meuUid).onSnapshot(function(s){var l=document.getElementById('amigos-list');var sub=document.getElementById('amigos-subtitulo');if(!l)return;"""
B1="""l.innerHTML=h;pintarSkinsRanking(l);}).catch(function(){l.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">Não foi possível carregar os amigos.</div>';});}"""
B2="""l.innerHTML=h;pintarSkinsRanking(l);},function(){var l2=document.getElementById('amigos-list');if(l2)l2.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">Não foi possível carregar os amigos.</div>';window._amigosOff=null;});}"""
C1="""function closeAmigos(){var ov=document.getElementById('amigos-overlay');if(ov)ov.classList.remove('show');}"""
C2="""function closeAmigos(){var ov=document.getElementById('amigos-overlay');if(ov)ov.classList.remove('show');if(window._amigosOff){window._amigosOff();window._amigosOff=null;window._amigosUid=null;}}"""
D1="""}).catch(function(){btn.disabled=false;btn.textContent='➕ Adicionar amigo';avisoDesafio('Não foi possível enviar o pedido.');});}"""
D2="""}).catch(function(err){btn.disabled=false;btn.textContent='➕ Adicionar amigo';avisoDesafio(err&&err.code==='permission-denied'?'Não foi possível enviar: esta aba não é a dona do login. Use uma aba anônima pra segunda conta.':'Não foi possível enviar o pedido.');});}"""
E1="""window._amigosAba=b.getAttribute('data-amigos-aba');renderAmigos();"""
E2="""window._amigosAba=b.getAttribute('data-amigos-aba');window._amigosForcar=true;renderAmigos();"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '_amigosOff' in js:
    print('PATCH-131 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2)]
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
print('PATCH-131 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
