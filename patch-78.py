# PATCH-78: Classificacao - conquistas no perfil
# No cartao do jogador, depois das informacoes: patente maxima ja
# alcancada, maior sequencia e medalhas desbloqueadas (vitorias,
# sequencia, partidas, paredes, patente alta). Usa dados que o
# jogo ja grava. Quarta rodada, item 5. Exige o patch-77.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function ultimasBolinhas(o){"""
A2="""    function conquistas(o){var b=[];var w=o.wins||0,ms=o.maxStreak||0,g=o.games||0,mr=o.maxRankPoints||0,tw=o.totalWalls||0;if(w>=1)b.push('🌱');if(w>=10)b.push('⭐');if(w>=50)b.push('🌟');if(w>=100)b.push('💫');if(w>=500)b.push('👑');if(ms>=5)b.push('🔥');if(ms>=10)b.push('🌋');if(g>=100)b.push('🎮');if(tw>=1000)b.push('🧱');if(mr>=1125)b.push('💎');if(mr>=23225)b.push('🏆');return[{label:'🏅 Conquistas',value:b.length?b.join(' '):'Nenhuma ainda'},{label:'Patente máxima',value:typeof getRank=='function'?getRank(mr):''},{label:'Maior sequência',value:ms+' vitória'+(ms===1?'':'s')}];}
    function ultimasBolinhas(o){"""
B1="""{label:'Últimas partidas',value:ultimasBolinhas(o)}].concat(comparacao(o));}"""
B2="""{label:'Últimas partidas',value:ultimasBolinhas(o)}].concat(conquistas(o)).concat(comparacao(o));}"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js:
    print('PATCH-78 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',js.count(B1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-78 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
