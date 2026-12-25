# PATCH-218: Trofeus da Arena clicaveis
# Um trofeu por temporada vencida, clicar mostra qual.
# Exige o patch-217.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      document.getElementById('trofeus-lista').innerHTML=trofeus.map(function(t){"""
A2="""      var trofeusArena=Array.isArray(s.trofeusArena)?s.trofeusArena:[];
      var htmlArena='<div style="margin-bottom:16px"><div style="color:#ffd700;font-weight:bold;font-size:15px;margin-bottom:8px">🏟️ Troféus da Arena</div>'+(trofeusArena.length?'<div style="display:flex;flex-wrap:wrap;gap:10px">'+trofeusArena.map(function(temp){
        return '<button data-trofeu-arena="'+temp+'" style="background:rgba(255,215,0,0.12);border:2px solid #ffd700;border-radius:14px;padding:12px 14px;font-size:34px;cursor:pointer">🏆</button>';
      }).join('')+'</div><div style="color:#b8a99a;font-size:12px;margin-top:8px">Toca num troféu pra ver a temporada.</div>':'<div style="color:#b8a99a;font-size:13px">Nenhum troféu da Arena ainda. Vença a final da temporada pra conquistar o primeiro!</div>')+'</div><div style="color:#ffd700;font-weight:bold;font-size:15px;margin-bottom:8px">🎖️ Conquistas</div>';
      document.getElementById('trofeus-lista').innerHTML=htmlArena+trofeus.map(function(t){"""
B1="""      ov.style.display='flex';
    }
    document.getElementById('btn-amigos').addEventListener('click', openAmigos);"""
B2="""      document.querySelectorAll('[data-trofeu-arena]').forEach(function(b){
        b.onclick=function(){window.avisoJogo('🏆 Campeão da Arena — Temporada '+b.getAttribute('data-trofeu-arena'));};
      });
      ov.style.display='flex';
    }
    document.getElementById('btn-amigos').addEventListener('click', openAmigos);"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'data-trofeu-arena' in js:
    print('PATCH-218 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2)]
for n,a,b in pares:print(n+':',js.count(a))
if not all(js.count(a)==1 for n,a,b in pares):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares:js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-218 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
