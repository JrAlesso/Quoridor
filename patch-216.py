# PATCH-216: Assistir so com lugar
# Convidado, agendado ou finalista.
# Exige o patch-215.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        corpo.appendChild(btnAssistir);"""
A2="""        corpo.appendChild(btnAssistir);
        var btnAoVivo=document.createElement('button');
        btnAoVivo.textContent='👀 Assistir a final ao vivo';
        btnAoVivo.style.cssText='width:100%;margin-top:12px;background:#ffd700;border:none;color:#1a1410;border-radius:12px;padding:13px;font-weight:bold;font-size:15px;cursor:pointer';
        btnAoVivo.onclick=function(){
          if(typeof currentUser==='undefined'||!currentUser){window.avisoJogo('Entre na sua conta pra assistir.');return;}
          db.collection('config').doc('arena').get().then(function(d){
            var a=d.exists?(d.data()||{}):{};
            var temLugar=(a.torcida1||[]).indexOf(currentUser)>=0||(a.torcida2||[]).indexOf(currentUser)>=0||(a.plateia||[]).indexOf(currentUser)>=0||currentUser===a.finalista1||currentUser===a.finalista2;
            if(!temLugar){window.avisoJogo('🚫 Só quem tem lugar garantido assiste a final: convidados da arquibancada e agendados da plateia.');return;}
            db.collection('salas').where('status','==','em_andamento').get().then(function(s){
              var sala=null;
              s.forEach(function(doc){var v=doc.data()||{};var nomes=[v.jogador1,v.jogador2];if(a.finalista1&&a.finalista2&&nomes.indexOf(a.finalista1)>=0&&nomes.indexOf(a.finalista2)>=0)sala=v;});
              if(!sala){window.avisoJogo('🏟️ Teu lugar está garantido! A final ainda não começou.');return;}
              var placar=sala.placar||[0,0];
              window.avisoJogo('👁️ Final ao vivo: '+a.finalista1+' '+(placar[0]||0)+' × '+(placar[1]||0)+' '+a.finalista2+' — rodada '+(sala.rodada||1)+' de 3.');
            }).catch(function(){window.avisoJogo('Não foi possível procurar a final.');});
          }).catch(function(){window.avisoJogo('Não foi possível conferir teu lugar.');});
        };
        corpo.appendChild(btnAoVivo);"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'btnAoVivo' in js:
    print('PATCH-216 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-216 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
