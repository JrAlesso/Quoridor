# PATCH-230: Salvar campos da Arena (auditoria Q1+Q2)
# Trofeu, finais, conquista, titulo do 3o e temporada
# passam a gravar de verdade; equipar conquista nao da erro.
# Exige o patch-229.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        medals: []
      };"""
A2="""        medals: [],
        trofeusArena: [],
        finaisArena: 0,
        conquistaEquipada: null,
        tituloArena: null,
        temporadaAtual: null
      };"""
B1="""medals: s.medals || []};"""
B2="""medals: s.medals || [], trofeusArena: Array.isArray(s.trofeusArena) ? s.trofeusArena : [], finaisArena: s.finaisArena || 0, conquistaEquipada: s.conquistaEquipada || null, tituloArena: s.tituloArena || null, temporadaAtual: s.temporadaAtual != null ? s.temporadaAtual : null};"""
C1="""medals:[]};"""
C2="""medals:[], trofeusArena:[], finaisArena:0, conquistaEquipada:null, tituloArena:null, temporadaAtual:null};"""
D1="""      userStats.medals = stats.medals || [];
      updateUserStats(currentUser, userStats);"""
D2="""      userStats.medals = stats.medals || [];
      if (stats.trofeusArena !== undefined) userStats.trofeusArena = Array.isArray(stats.trofeusArena) ? stats.trofeusArena : [];
      if (stats.finaisArena !== undefined) userStats.finaisArena = stats.finaisArena || 0;
      if (stats.conquistaEquipada !== undefined) userStats.conquistaEquipada = stats.conquistaEquipada || null;
      if (stats.tituloArena !== undefined) userStats.tituloArena = stats.tituloArena || null;
      if (stats.temporadaAtual !== undefined) userStats.temporadaAtual = stats.temporadaAtual != null ? stats.temporadaAtual : null;
      updateUserStats(currentUser, userStats);"""
E1="""          if(typeof saveStats==='function')saveStats();"""
E2="""          if(typeof saveStats==='function')saveStats(st);"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'userStats.trofeusArena' in js:
    print('PATCH-230 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2)]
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
print('PATCH-230 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
