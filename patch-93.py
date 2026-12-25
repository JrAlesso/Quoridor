# PATCH-93: Correcao da auditoria I9 - desistencia fora do historico
# Quem desistia perdia 50 ELO e contava derrota, mas nao entrava
# no historico, entao nao ganhava a bolinha vermelha nas ultimas
# partidas. Agora a desistencia registra a derrota no historico
# igual ao fim normal da partida. Exige o patch-92.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""          _st.streak = 0;
          saveStats(_st);"""
A2="""          _st.streak = 0;
          if (!Array.isArray(_st.history)) _st.history = [];
          _st.history.unshift({
            date: Date.now(),
            mode: 'Online',
            result: 'Derrota',
            points: -50,
            walls: (typeof seriesStats !== 'undefined' && seriesStats) ? seriesStats.userWalls : 0,
            moves: (typeof seriesStats !== 'undefined' && seriesStats) ? seriesStats.userMoves : 0,
            rounds: (typeof config !== 'undefined' && config) ? config.rounds : 1,
            time: (typeof config !== 'undefined' && config) ? config.time : 30,
            xp: 0
          });
          if (_st.history.length > 100) _st.history.pop();
          saveStats(_st);"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js:
    print('PATCH-93 ja aplicado. Nada foi alterado.');sys.exit(0)
print('A:',js.count(A1))
if js.count(A1)!=1:
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(A1,A2)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-93 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
