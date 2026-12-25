# PATCH-214: Mini cards dos convidados
# Arquibancada mostra quem foi convidado por cada lado.
# Exige o patch-213.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""          olho.textContent='👁️ '+total+'/120 espectadores com lugar garantido';
          corpo.appendChild(olho);"""
A2="""          olho.textContent='👁️ '+total+'/120 espectadores com lugar garantido';
          corpo.appendChild(olho);
          function miniCards(titulo,lista){
            if(!lista.length)return '';
            return '<div style="margin-top:14px;text-align:left"><div style="color:#ffd700;font-weight:bold;font-size:13px;margin-bottom:8px">🎟️ '+titulo+' ('+lista.length+'/10)</div><div style="display:flex;flex-wrap:wrap;gap:8px">'+lista.map(function(nome){
              return '<div style="background:rgba(255,215,0,0.08);border:1px solid rgba(212,163,115,0.45);border-radius:10px;padding:8px 10px;font-size:13px;color:#f0e6d3">👤 '+escHtml(nome)+'</div>';
            }).join('')+'</div></div>';
          }
          var arquibancada=document.createElement('div');
          arquibancada.innerHTML=miniCards('Convidados do 1º',a.torcida1||[])+miniCards('Convidados do 2º',a.torcida2||[]);
          corpo.appendChild(arquibancada);"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'miniCards' in js:
    print('PATCH-214 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-214 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
