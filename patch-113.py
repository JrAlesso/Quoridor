# PATCH-113: Remover conquistas do perfil
# Sai a linha de conquistas, a legenda e todo o calculo de
# medalhas do perfil, sem codigo morto. Ficam patente maxima,
# maior sequencia e ultimas partidas, na mesma ordem.
# Exige o patch-112.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function conquistas(o){var b=[];var w=numSeguro(o.wins),ms=Math.max(numSeguro(o.maxStreak),numSeguro(o.streak)),g=numSeguro(o.games),mr=Math.max(numSeguro(o.maxRankPoints),numSeguro(o.rankPoints)),tw=numSeguro(o.totalWalls);if(w>=1)b.push('🌱');if(w>=10)b.push('⭐');if(w>=50)b.push('🌟');if(w>=100)b.push('💫');if(w>=500)b.push('👑');if(ms>=5)b.push('🔥');if(ms>=10)b.push('🌋');if(g>=100)b.push('🎮');if(tw>=1000)b.push('🧱');if(mr>=625)b.push('💎');if(mr>=23225)b.push('🏆');return[{label:'Patente máxima',value:typeof getRank=='function'?getRank(mr):''},{label:'Maior sequência',value:ms+' vitória'+(ms===1?'':'s')},{label:'Últimas partidas (antiga → recente)',value:ultimasBolinhas(o)},{label:'🏅 Conquistas',value:b.length?b.join(' '):'Nenhuma ainda'},{label:'Legenda',value:'🌱1 ⭐10 🌟50 💫100 👑500 vitórias • 🔥5 🌋10 sequência • 🎮100 partidas • 🧱1000 paredes • 💎625 🏆23225 ELO'}];}
"""
A2="""    function dadosExtrasPerfil(o){var ms=Math.max(numSeguro(o.maxStreak),numSeguro(o.streak)),mr=Math.max(numSeguro(o.maxRankPoints),numSeguro(o.rankPoints));return[{label:'Patente máxima',value:typeof getRank=='function'?getRank(mr):''},{label:'Maior sequência',value:ms+' vitória'+(ms===1?'':'s')},{label:'Últimas partidas (antiga → recente)',value:ultimasBolinhas(o)}];}
"""
B1="""].concat(conquistas(o)).concat(comparacao(o));"""
B2="""].concat(dadosExtrasPerfil(o)).concat(comparacao(o));"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function dadosExtrasPerfil(o){' in js:
    print('PATCH-113 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2)]
ck=[(n,js.count(a)) for n,a,b in pares]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares:js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-113 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
