# PATCH-203: Assistir a final ao vivo
# Torcida ve placar e estado da partida em tempo real.
# Exige o patch-202.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        corpo.querySelectorAll('[data-torcer]').forEach(function(btn){"""
A2="""        var btnAssistir=document.createElement('button');
        btnAssistir.textContent='👀 Assistir a final ao vivo';
        btnAssistir.style.cssText='width:100%;margin-top:12px;background:rgba(255,215,0,0.12);border:1px solid #d4a373;color:#ffd700;border-radius:12px;padding:13px;font-weight:bold;font-size:15px;cursor:pointer';
        btnAssistir.onclick=function(){
          btnAssistir.disabled=true;btnAssistir.textContent='⏳ Procurando a final...';
          db.collection('salas').where('status','==','em_andamento').get().then(function(s){
            var sala=null;
            s.forEach(function(d){var v=d.data()||{};var nomes=[v.jogador1,v.jogador2];if(f1&&f2&&nomes.indexOf(f1.n)>=0&&nomes.indexOf(f2.n)>=0)sala=v;});
            if(!sala){window.avisoJogo('A final ainda não começou.');btnAssistir.disabled=false;btnAssistir.textContent='👀 Assistir a final ao vivo';return;}
            var placar=sala.placar||[0,0];
            window.avisoJogo('🏟️ Final ao vivo: '+f1.n+' '+(placar[0]||0)+' × '+(placar[1]||0)+' '+f2.n+' — rodada '+(sala.rodada||1)+' de 3.');
            btnAssistir.disabled=false;btnAssistir.textContent='👀 Assistir a final ao vivo';
          }).catch(function(){window.avisoJogo('Não foi possível procurar a final.');btnAssistir.disabled=false;btnAssistir.textContent='👀 Assistir a final ao vivo';});
        };
        corpo.appendChild(btnAssistir);
        corpo.querySelectorAll('[data-torcer]').forEach(function(btn){"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'Assistir a final ao vivo' in js:
    print('PATCH-203 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-203 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
