# PATCH-197: Tela de Trofeus
# Conquistas desbloqueadas/bloqueadas a partir das
# estatisticas que ja existem.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    document.getElementById('btn-trofeus').addEventListener('click', function(){ window.avisoJogo('Troféus em breve!'); });"""
A2="""    document.getElementById('btn-trofeus').style.opacity='1';
    document.getElementById('btn-trofeus').addEventListener('click', function(){ abrirTrofeus(); });
    function abrirTrofeus(){
      var s=(typeof getStats==='function')?getStats():{};
      var trofeus=[
        ['🏆','Primeira vitória','Vença 1 partida online',(s.wins||0)>=1,(s.wins||0)+'/1'],
        ['🥉','Veterano','Vença 10 partidas online',(s.wins||0)>=10,(s.wins||0)+'/10'],
        ['🥈','Campeão','Vença 50 partidas online',(s.wins||0)>=50,(s.wins||0)+'/50'],
        ['🥇','Lenda viva','Vença 100 partidas online',(s.wins||0)>=100,(s.wins||0)+'/100'],
        ['🔥','Em chamas','Sequência de 3 vitórias',(s.maxStreak||0)>=3,(s.maxStreak||0)+'/3'],
        ['🌋','Imparável','Sequência de 5 vitórias',(s.maxStreak||0)>=5,(s.maxStreak||0)+'/5'],
        ['☄️','Fenômeno','Sequência de 10 vitórias',(s.maxStreak||0)>=10,(s.maxStreak||0)+'/10'],
        ['🎖️','Ouro','Alcance 325 ELO',(s.maxRankPoints||0)>=325,Math.round(s.maxRankPoints||0)+'/325'],
        ['💎','Diamante','Alcance 1.125 ELO',(s.maxRankPoints||0)>=1125,Math.round(s.maxRankPoints||0)+'/1125'],
        ['👑','Mestre','Alcance 1.925 ELO',(s.maxRankPoints||0)>=1925,Math.round(s.maxRankPoints||0)+'/1925'],
        ['⭐','Nível 10','Alcance o nível 10',(s.level||1)>=10,(s.level||1)+'/10'],
        ['🌟','Nível 25','Alcance o nível 25',(s.level||1)>=25,(s.level||1)+'/25'],
        ['💫','Nível 50','Alcance o nível 50',(s.level||1)>=50,(s.level||1)+'/50'],
        ['⚔️','Maratonista','Jogue 100 partidas online',(s.games||0)>=100,(s.games||0)+'/100']
      ];
      var ganhos=trofeus.filter(function(t){return t[3];}).length;
      var ov=document.getElementById('trofeus-overlay');
      if(!ov){
        ov=document.createElement('div');ov.id='trofeus-overlay';
        ov.style.cssText='position:fixed;inset:0;background:rgba(0,0,0,0.75);display:none;align-items:center;justify-content:center;z-index:9998;padding:16px;box-sizing:border-box';
        ov.innerHTML='<div style="background:#1a1410;border:1px solid #d4a373;border-radius:16px;max-width:420px;width:100%;max-height:85vh;display:flex;flex-direction:column;padding:18px;box-sizing:border-box"><div style="display:flex;align-items:center;justify-content:space-between"><div style="color:#ffd700;font-weight:bold;font-size:18px">🏆 Troféus</div><button id="trofeus-fechar" style="background:none;border:none;color:#f0e6d3;font-size:20px;cursor:pointer">✕</button></div><div id="trofeus-sub" style="color:#b8a99a;font-size:13px;margin:4px 0 12px"></div><div id="trofeus-lista" style="overflow-y:auto"></div></div>';
        document.body.appendChild(ov);
        document.getElementById('trofeus-fechar').onclick=function(){ov.style.display='none';};
        ov.addEventListener('click',function(e){if(e.target===ov)ov.style.display='none';});
      }
      document.getElementById('trofeus-sub').textContent=ganhos+' de '+trofeus.length+' conquistas desbloqueadas';
      document.getElementById('trofeus-lista').innerHTML=trofeus.map(function(t){
        return '<div style="display:flex;align-items:center;gap:12px;padding:10px 12px;margin-bottom:8px;border-radius:12px;border:1px solid '+(t[3]?'rgba(255,215,0,0.55)':'rgba(212,163,115,0.2)')+';background:'+(t[3]?'rgba(255,215,0,0.08)':'rgba(255,255,255,0.02)')+';opacity:'+(t[3]?'1':'0.55')+'"><div style="font-size:28px">'+(t[3]?t[0]:'🔒')+'</div><div style="flex:1"><div style="color:#f0e6d3;font-weight:bold;font-size:15px">'+t[1]+'</div><div style="color:#b8a99a;font-size:12px">'+t[2]+'</div></div><div style="color:'+(t[3]?'#ffd700':'#b8a99a')+';font-size:12px;font-weight:bold">'+(t[3]?'✅':t[4])+'</div></div>';
      }).join('');
      ov.style.display='flex';
    }"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'abrirTrofeus' in js:
    print('PATCH-197 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-197 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
