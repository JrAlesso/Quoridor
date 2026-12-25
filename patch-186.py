# PATCH-186: Silencio profissional
# Sem texto desnecessario. Icone discreto no titulo do
# chat quando silenciado. Exige o patch-185.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""                avisoDesafio(silenciado?'Silêncio removido.':'Amigo silenciado. Sem bolinha dele.');"""
A2="""                avisoDesafio(silenciado?'Silêncio removido.':'Amigo silenciado.');
                titulo.textContent='💬 '+(nome||'Amigo')+(silenciado?'':' 🔕');"""
B1="""        titulo.textContent='💬 '+(nome||'Amigo');"""
B2="""        var _silTitulo=false;try{_silTitulo=localStorage.getItem('quoridor_chat_silencio_'+amigoUid)==='1';}catch(e){}
        titulo.textContent='💬 '+(nome||'Amigo')+(_silTitulo?' 🔕':'');"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '_silTitulo' in js:
    print('PATCH-186 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-186 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
