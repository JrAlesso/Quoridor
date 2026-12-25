# PATCH-181: Notificacao ao vivo sem furo
# Chat aberto nao acende bolinha; bolinha do amigo
# redesenha junto. Exige o patch-180.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""              ms.forEach(function(m){var v=m.data()||{};if(v.de!==meuUid&&v.em>desde)novas.push({tipo:'mensagem',uid:outroUid,nome:outroNome,texto:v.texto,em:v.em});});"""
A2="""              ms.forEach(function(m){var v=m.data()||{};var chatAberto=window._chatAmigo&&window._chatAmigo.uid===outroUid;if(v.de!==meuUid&&v.em>desde&&!chatAberto)novas.push({tipo:'mensagem',uid:outroUid,nome:outroNome,texto:v.texto,em:v.em});});"""
B1="""      setInterval(buscar,5000);setTimeout(buscar,300);"""
B2="""      setInterval(buscar,5000);setTimeout(buscar,300);
      setInterval(desenharSino,1000);"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'chatAberto' in js:
    print('PATCH-181 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-181 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
