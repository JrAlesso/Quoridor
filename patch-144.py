# PATCH-144: Textos certos com bloqueio
# Perfil e envio de pedido mostram bloqueio, nao pedido
# nem amizade. Exige o patch-143.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""if(d.exists){btn.textContent='✅ Vocês são amigos';avisoDesafio('Vocês já têm uma relação de amizade.');return;}"""
A2="""if(d.exists){var _a=d.data()||{};if(_a.status==='bloqueada'){btn.textContent='🚫 Bloqueio ativo';avisoDesafio('Há um bloqueio entre vocês.');}else if(_a.status==='aceita'){btn.textContent='✅ Vocês são amigos';avisoDesafio('Vocês já são amigos.');}else{btn.textContent=_a.de===meuUid?'⏳ Pedido enviado':'📩 Pedido recebido';avisoDesafio('Já existe um pedido entre vocês.');}return;}"""
B1="""ba.textContent=a.status==='aceita'?'✅ Vocês são amigos':(a.de===meuUid?'⏳ Pedido enviado':'📩 Pedido recebido');"""
B2="""ba.textContent=a.status==='bloqueada'?'🚫 Bloqueio ativo':a.status==='aceita'?'✅ Vocês são amigos':(a.de===meuUid?'⏳ Pedido enviado':'📩 Pedido recebido');"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'Há um bloqueio entre vocês.' in js:
    print('PATCH-144 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-144 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
