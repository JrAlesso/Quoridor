# PATCH-194: Som de notificacao mais forte
# Dois apitos, volume maior, vibracao mais forte.
# Exige o patch-193.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        try{if(navigator.vibrate)navigator.vibrate(80);}catch(e){}"""
A2="""        try{if(navigator.vibrate)navigator.vibrate([120,60,120]);}catch(e){}"""
B1="""          var o=ctx.createOscillator(),g=ctx.createGain();
          o.type='sine';o.frequency.value=880;
          g.gain.setValueAtTime(0.12,ctx.currentTime);
          g.gain.exponentialRampToValueAtTime(0.001,ctx.currentTime+0.25);
          o.connect(g);g.connect(ctx.destination);
          o.start();o.stop(ctx.currentTime+0.25);"""
B2="""          [0,0.28].forEach(function(atraso){
            var o=ctx.createOscillator(),g=ctx.createGain();
            o.type='sine';o.frequency.value=880;
            g.gain.setValueAtTime(0.3,ctx.currentTime+atraso);
            g.gain.exponentialRampToValueAtTime(0.001,ctx.currentTime+atraso+0.22);
            o.connect(g);g.connect(ctx.destination);
            o.start(ctx.currentTime+atraso);o.stop(ctx.currentTime+atraso+0.22);
          });"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '120,60,120' in js:
    print('PATCH-194 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-194 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
