# PATCH-65: barrinha de progresso da patente inteira
# A barra media o progresso dentro da subdivisao (Bronze = 10 pts)
# e uma vitoria de 20 pulava duas subdivisoes voltando ao mesmo %,
# parecendo travada. Agora mede a patente inteira (Bronze 0 a 50):
# ganhar 20 enche 40%. Vale pro lobby e pra Classificacao, e o
# texto do card vira "Bronze -> Prata - 40%". Exige o patch-61.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""          var pts = points - acumulado;
          var idx = Math.floor(pts / p.pontosPorSub);
          return Math.min(100, Math.max(0, ((pts - idx * p.pontosPorSub) / p.pontosPorSub) * 100));"""
A2="""          var pts = points - acumulado;
          if (p.nome === 'Imortal') return 100;
          return Math.min(100, Math.max(0, (pts / total) * 100));"""
B1="""var progPat=typeof obterProgresso=='function'?Math.round(obterProgresso(elo)):0;"""
B2=B1+"""var proxTier=null;if(typeof PATENTES!='undefined'&&patObj){for(var pi=0;pi<PATENTES.length-1;pi++){if(PATENTES[pi].nome===patObj.nome){proxTier=PATENTES[pi+1].nome;break;}}}"""
C1="""(proxPat?pat+' → '+proxPat+' • '+progPat+'%':'👑 Patente máxima')"""
C2="""(proxTier?patObj.nome+' → '+proxTier+' • '+progPat+'%':'👑 Patente máxima')"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in js:
    print('PATCH-65 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',js.count(B1)),('C',js.count(C1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2).replace(C1,C2)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-65 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
