# PATCH-151: Sem autoamizade
# Pedido pra si mesmo e barrado, busca nao mostra o
# proprio ID e autoamizade antiga some da lista.
# Exige o patch-150.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""function pedirAmizade(nome,btn){var meuUid=meuUidAmigos(),alvoUid=uidDoJogador(nome);if(!meuUid||!alvoUid){avisoDesafio('Não foi possível enviar o pedido.');return;}"""
A2="""function pedirAmizade(nome,btn){var meuUid=meuUidAmigos(),alvoUid=uidDoJogador(nome);if(!meuUid||!alvoUid){avisoDesafio('Não foi possível enviar o pedido.');return;}if(meuUid===alvoUid){avisoDesafio('Você não pode adicionar a si mesmo.');return;}"""
B1="""&&p.n.toLowerCase()!==(currentUser||'').toLowerCase()&&!(window._relacionadosUids&&window._relacionadosUids[p.uid]);"""
B2="""&&p.n.toLowerCase()!==(currentUser||'').toLowerCase()&&p.uid!==meuUidAmigos()&&!(window._relacionadosUids&&window._relacionadosUids[p.uid]);"""
C1="""s.forEach(function(d){var a=d.data()||{};a.id=d.id;"""
C2="""s.forEach(function(d){var a=d.data()||{};a.id=d.id;if(a.membros&&a.membros.length===2&&a.membros[0]===a.membros[1])return;"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'Você não pode adicionar a si mesmo.' in js:
    print('PATCH-151 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2)]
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
print('PATCH-151 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
