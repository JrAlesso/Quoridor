# PATCH-209: Olho de espectadores
# Convidados na arquibancada + agendados invisiveis.
# Exige o patch-208.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        corpo.appendChild(btnAssistir);"""
A2="""        corpo.appendChild(btnAssistir);
        db.collection('config').doc('arena').get().then(function(d){
          var a=d.exists?(d.data()||{}):{};
          var total=(a.torcida1||[]).length+(a.torcida2||[]).length+(a.plateia||[]).length;
          var olho=document.createElement('div');
          olho.style.cssText='text-align:center;color:#b8a99a;font-size:13px;margin-top:10px';
          olho.textContent='👁️ '+total+'/120 espectadores com lugar garantido';
          corpo.appendChild(olho);
        }).catch(function(){});"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'espectadores com lugar garantido' in js:
    print('PATCH-209 ja aplicado. Nada foi alterado.');sys.exit(0)
print('A:',js.count(A1))
if js.count(A1)!=1:
    print('ERRO: o ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(A1,A2)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-209 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
