# PATCH-130: Busca nao acha quem ja e amigo/pedido
# Quem ja tem amizade ou pedido contigo some da busca, e
# pedirAmizade nunca sobrescreve documento existente.
# Exige o patch-129.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""s.forEach(function(d){var a=d.data()||{};a.id=d.id;if(a.status==='aceita')amigos.push(a);else if(a.para===meuUid)pedidos.push(a);else enviados.push(a);});"""
A2="""window._relacionadosUids={};s.forEach(function(d){var a=d.data()||{};a.id=d.id;(a.membros||[]).forEach(function(u){if(u!==meuUid)window._relacionadosUids[u]=true;});if(a.status==='aceita')amigos.push(a);else if(a.para===meuUid)pedidos.push(a);else enviados.push(a);});"""
B1="""var achados=lista.filter(function(p){return (p.n.toLowerCase().indexOf(termo)>=0||String(p.uid).toLowerCase().indexOf(termo)>=0)&&p.n.toLowerCase()!==(currentUser||'').toLowerCase();}).slice(0,5);"""
B2="""var achados=lista.filter(function(p){return (p.n.toLowerCase().indexOf(termo)>=0||String(p.uid).toLowerCase().indexOf(termo)>=0)&&p.n.toLowerCase()!==(currentUser||'').toLowerCase()&&!(window._relacionadosUids&&window._relacionadosUids[p.uid]);}).slice(0,5);"""
C1="""btn.disabled=true;btn.textContent='Enviando...';db.collection('amizades').doc(amizadeId(meuUid,alvoUid)).set("""
C2="""btn.disabled=true;btn.textContent='Enviando...';var _refAmiz=db.collection('amizades').doc(amizadeId(meuUid,alvoUid));_refAmiz.get().then(function(d){if(d.exists){btn.textContent='✅ Vocês são amigos';avisoDesafio('Vocês já têm uma relação de amizade.');return;}_refAmiz.set("""
D1="""status:'pendente',criadoEm:Date.now()}).then(function(){btn.textContent='⏳ Pedido enviado';"""
D2="""status:'pendente',criadoEm:Date.now()}).then(function(){btn.textContent='⏳ Pedido enviado';"""
# D fecha o get().then aberto no C: troca o catch final
E1="""avisoDesafio('Pedido de amizade enviado para '+nome+'.');}).catch(function(){btn.disabled=false;btn.textContent='➕ Adicionar amigo';avisoDesafio('Não foi possível enviar o pedido.');});}"""
E2="""avisoDesafio('Pedido de amizade enviado para '+nome+'.');});}).catch(function(){btn.disabled=false;btn.textContent='➕ Adicionar amigo';avisoDesafio('Não foi possível enviar o pedido.');});}"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '_relacionadosUids' in js:
    print('PATCH-130 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('E',E1,E2)]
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
print('PATCH-130 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
