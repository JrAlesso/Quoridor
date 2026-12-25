# PATCH-239: Login uma vez so
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        form.addEventListener('submit', async function (e) {
            e.preventDefault();
            e.stopPropagation();"""
A2="""        form.addEventListener('submit', async function (e) {
            e.preventDefault();
            e.stopPropagation();
            if (window._enviandoLogin) return;
            window._enviandoLogin = true;
            setTimeout(function(){ window._enviandoLogin = false; }, 4000);"""
B1="""        novoForm.addEventListener('submit', async function (e) {
            e.preventDefault();
            e.stopPropagation();"""
B2="""        novoForm.addEventListener('submit', async function (e) {
            e.preventDefault();
            e.stopPropagation();
            if (window._enviandoLogin) return;
            window._enviandoLogin = true;
            setTimeout(function(){ window._enviandoLogin = false; }, 4000);"""
js=open(JS,encoding='utf-8').read()
if '_enviandoLogin' in js:
    print('PATCH-239 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2)]
for n,a,b in pares: print(n+':',js.count(a))
if not all(js.count(a)==1 for n,a,b in pares):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares: js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    shutil.copy2(JS+'.bak_'+ts,JS);print('ERRO sintaxe, restaurado');sys.exit(1)
print('PATCH-239 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
