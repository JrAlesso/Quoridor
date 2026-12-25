# PATCH-101: Cosmeticos da auditoria
# "Faltam X ELO" sem fracao, 🔥 tambem no podio, ELO da
# comparacao com uma casa, "Sequencia atual" no rotulo e o
# banner do desafio mostrando rodadas e tempo da partida.
# Exige o patch-100.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""var faltam=acima===null?0:(acima-elo+1);"""
A2="""var faltam=acima===null?0:Math.ceil(acima-elo+1);"""
B1="""<div class="podio-nome">'+escHtml(p.n)+(eu?' (você)':'')+'</div>"""
B2="""<div class="podio-nome">'+escHtml(p.n)+(eu?' (você)':'')+(p.st>=3?' <span class="ranking-streak">🔥'+p.st+'</span>':'')+'</div>"""
C1="""function linha(lb,meu,dele){var m=meu>dele?' ✅':(meu<dele?' ❌':' 🤝');return{label:lb,value:meu+' × '+dele+m};}"""
C2="""function linha(lb,meu,dele){var m=meu>dele?' ✅':(meu<dele?' ❌':' 🤝');var fm=function(v){return lb==='ELO'?numSeguro(v).toFixed(1):v;};return{label:lb,value:fm(meu)+' × '+fm(dele)+m};}"""
D1="""linha('Sequência',s.streak||0,o.streak||0)"""
D2="""linha('Sequência atual',s.streak||0,o.streak||0)"""
E1="""window._desafioFila.push({id:d.id,quem:dt.jogador1,expiraEm:dt.desafioExpiraEm||0});"""
E2="""window._desafioFila.push({id:d.id,quem:dt.jogador1,expiraEm:dt.desafioExpiraEm||0,rodadas:dt.rodadas||1,tempo:dt.tempo||30});"""
F1="""msg.textContent='⚔️ '+item.quem+' te desafiou pra uma partida!'+(r!==null?' ('+r+'s)':'');"""
F2="""msg.textContent='⚔️ '+item.quem+' te desafiou pra uma partida!'+(item.rodadas?' ('+item.rodadas+(item.rodadas===1?' rodada':' rodadas')+' • '+item.tempo+'s por jogada)':'')+(r!==null?' ('+r+'s)':'');"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'rodadas:dt.rodadas||1' in js:
    print('PATCH-101 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2),('F',F1,F2)]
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
print('PATCH-101 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
