# PATCH-121: Amigos fase 2 - botao de amizade no perfil
# No perfil de outro jogador: Adicionar amigo / Pedido enviado /
# Pedido recebido / Amigos. Pedido grava em amizades/{par}.
# Exige o patch-120 e as regras novas publicadas.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function posicaoUnica(lista,nome){"""
A2="""    function amizadeId(uidA,uidB){return [uidA,uidB].sort().join('_');}
    function uidDoJogador(nome){var l=window._rankingJogadores||[];for(var i=0;i<l.length;i++){if(l[i].n.toLowerCase()===String(nome).toLowerCase())return l[i].uid;}return null;}
    function pedirAmizade(nome,btn){var meuUid=window.currentUserId,alvoUid=uidDoJogador(nome);if(!meuUid||!alvoUid){avisoDesafio('Não foi possível enviar o pedido.');return;}btn.disabled=true;btn.textContent='Enviando...';db.collection('amizades').doc(amizadeId(meuUid,alvoUid)).set({membros:[meuUid,alvoUid].sort(),de:meuUid,para:alvoUid,deNome:currentUser,paraNome:nome,status:'pendente',criadoEm:Date.now()}).then(function(){btn.textContent='⏳ Pedido enviado';avisoDesafio('Pedido de amizade enviado para '+nome+'.');}).catch(function(){btn.disabled=false;btn.textContent='➕ Adicionar amigo';avisoDesafio('Não foi possível enviar o pedido.');});}
    function botaoAmizade(nome,content){var meuUid=window.currentUserId,alvoUid=uidDoJogador(nome);if(!meuUid||!alvoUid||meuUid===alvoUid)return;var ba=document.createElement('button');ba.textContent='➕ Adicionar amigo';ba.style.cssText='width:100%;margin-top:10px;background:rgba(255,215,140,0.12);border:1px solid rgba(255,215,0,0.45);color:#ffd700;border-radius:12px;padding:12px;font-weight:bold;font-size:15px;cursor:pointer;';ba.onclick=function(){pedirAmizade(nome,ba);};content.appendChild(ba);db.collection('amizades').doc(amizadeId(meuUid,alvoUid)).get().then(function(d){if(!d.exists)return;var a=d.data()||{};ba.disabled=true;ba.style.opacity='0.75';ba.textContent=a.status==='aceita'?'✅ Vocês são amigos':(a.de===meuUid?'⏳ Pedido enviado':'📩 Pedido recebido');}).catch(function(){});}
    function posicaoUnica(lista,nome){"""
B1="""bt.onclick=function(){desafiarJogador(nome);};content.appendChild(bt);}}"""
B2="""bt.onclick=function(){desafiarJogador(nome);};content.appendChild(bt);botaoAmizade(nome,content);}}"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function pedirAmizade(nome,btn){' in js:
    print('PATCH-121 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2)]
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
print('PATCH-121 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
