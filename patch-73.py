# PATCH-73: Classificacao - ultimas partidas
# Bolinhas verde/vermelha das ultimas 5 partidas online, no card
# fixo e no cartao de cada jogador. Usa o historico que o jogo ja
# grava no fim de cada partida online. Quarta rodada, item 3.
# Exige o patch-72.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');CS=os.path.join(R,'public','style.css')
A1="""function comparacao(o){"""
A2="""function ultimasBolinhas(o){var h=(o&&o.history)||[];var ult=h.slice(0,5).reverse();if(!ult.length)return '—';return ult.map(function(x){return x.result==='Vitória'?'🟢':'🔴';}).join('');}function comparacao(o){"""
B1="""{label:'Taxa de vitórias',value:(o.games>0?((o.wins/o.games)*100).toFixed(1)+'%':'0%')},"""
B2=B1+"""{label:'Últimas partidas',value:ultimasBolinhas(o)},"""
C1="""📤 Compartilhar minha posição</button>';c.style.display='block';"""
C2="""📤 Compartilhar minha posição</button>'+(ultimasBolinhas(s)!=='—'?'<div class="ranking-ultimas">Últimas partidas: '+ultimasBolinhas(s)+'</div>':'')+'';c.style.display='block';"""
D1="""    .ranking-compartilhar:active{transform:scale(0.97)}"""
D2=D1+"""
    .ranking-ultimas{text-align:center;color:#b8a99a;font-size:12px;font-weight:700;margin-top:10px;letter-spacing:2px}"""
try:
    js=open(JS,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in js and D2 in cs:
    print('PATCH-73 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',js.count(B1)),('C',js.count(C1)),('D',cs.count(D1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in(JS,CS):shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2).replace(C1,C2);cs=cs.replace(D1,D2)
open(JS,'w',encoding='utf-8').write(js);open(CS,'w',encoding='utf-8').write(cs)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in(JS,CS):shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-73 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
