# PATCH-72: Classificacao - comparar jogadores
# Ao tocar num jogador, o cartao dele ganha uma secao "Voce x ele"
# com ELO, vitorias, aproveitamento, nivel e sequencia lado a lado.
# ✅ = voce na frente, ❌ = ele na frente, 🤝 = empate.
# Quarta rodada, item 2. Exige o patch-71.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""function dados(o){"""
A2="""function comparacao(o){if(typeof currentUser=='undefined'||nome===currentUser||typeof getStats!='function')return[];var s=getStats();function linha(lb,meu,dele){var m=meu>dele?' ✅':(meu<dele?' ❌':' 🤝');return{label:lb,value:meu+' × '+dele+m};}var apMeu=s.games?Math.round(s.wins/s.games*100):0;var apDele=o.games?Math.round((o.wins||0)/o.games*100):0;return[{label:'⚔️ Você × '+nome,value:''},linha('ELO',s.rankPoints||0,o.rankPoints||0),linha('Vitórias',s.wins||0,o.wins||0),linha('Aproveitamento %',apMeu,apDele),linha('Nível',s.level||1,o.level||1),linha('Sequência',s.streak||0,o.streak||0)];}function dados(o){"""
B1="""{label:'Pontos (ELO)',value:(o.rankPoints||0).toFixed(1)}];}"""
B2="""{label:'Pontos (ELO)',value:(o.rankPoints||0).toFixed(1)}].concat(comparacao(o));}"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js:
    print('PATCH-72 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-72 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
