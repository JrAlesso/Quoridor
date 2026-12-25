# PATCH-242: Arena placar sem dobrar + convocacao merge
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""                    var _ehFinal=_ar.status!=='encerrada'&&_nomesFinal.indexOf(_jogadores[0])>=0&&_nomesFinal.indexOf(_jogadores[1])>=0;"""
A2="""                    var _ehFinal=_ar.status!=='encerrada'&&_nomesFinal.indexOf(_jogadores[0])>=0&&_nomesFinal.indexOf(_jogadores[1])>=0&&_jogadores[winner]===currentUser;"""
B1="""              placar:[0,0],criadoEm:Date.now()
            }).catch(function(){});"""
B2="""              placar:[0,0],criadoEm:Date.now()
            },{merge:true}).catch(function(){});"""
js=open(JS,encoding='utf-8').read()
if "_jogadores[winner]===currentUser" in js:
    print('PATCH-242 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-242 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
