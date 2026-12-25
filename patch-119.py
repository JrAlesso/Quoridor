# PATCH-119: Quinta rodada 7 - aba da semana
# Nova aba Semana: quem mais venceu nos ultimos 7 dias,
# contando do historico de partidas de cada jogador.
# Exige o patch-117 (o 118 de estatisticas foi recusado).
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
HTML=os.path.join(R,'public','index.html')
A1="""<button class="ranking-aba" data-ordem="aproveitamento">Aproveitamento</button>"""
A2="""<button class="ranking-aba" data-ordem="aproveitamento">Aproveitamento</button><button class="ranking-aba" data-ordem="semana">Semana</button>"""
B1="""pcm:numSeguro(t.games)>=10?Math.min(1,numSeguro(t.wins)/numSeguro(t.games)):-1,on:numSeguro(a.lastSeenOnline)});"""
B2="""pcm:numSeguro(t.games)>=10?Math.min(1,numSeguro(t.wins)/numSeguro(t.games)):-1,on:numSeguro(a.lastSeenOnline),sem:(function(){var h=Array.isArray(t.history)?t.history:[],limite=Date.now()-7*24*60*60*1000,c=0;for(var i=0;i<h.length;i++){if(h[i]&&h[i].result==='Vitória'&&numSeguro(h[i].date)>=limite)c++;}return c;})()});"""
C1="""var campo=window.rankingOrdem=='vitorias'?'v':window.rankingOrdem=='sequencia'?'st':window.rankingOrdem=='aproveitamento'?'pc':'e';"""
C2="""var campo=window.rankingOrdem=='vitorias'?'v':window.rankingOrdem=='sequencia'?'st':window.rankingOrdem=='aproveitamento'?'pc':window.rankingOrdem=='semana'?'sem':'e';"""
D1="""return ordem=='vitorias'?p.v+'V':ordem=='sequencia'?'🔥'+p.st:ordem=='aproveitamento'?Math.round(p.pc*100)+'%':p.e+' ELO';"""
D2="""return ordem=='vitorias'?p.v+'V':ordem=='sequencia'?'🔥'+p.st:ordem=='aproveitamento'?Math.round(p.pc*100)+'%':ordem=='semana'?p.sem+'V na semana':p.e+' ELO';"""
E1="""window.rankingOrdem=='aproveitamento'?Math.round(p.pc*100)+'<span class="ranking-elo-label">%</span>':p.e+'<span class="ranking-elo-label"> ELO</span>'"""
E2="""window.rankingOrdem=='aproveitamento'?Math.round(p.pc*100)+'<span class="ranking-elo-label">%</span>':window.rankingOrdem=='semana'?p.sem+'<span class="ranking-elo-label"> V semana</span>':p.e+'<span class="ranking-elo-label"> ELO</span>'"""
try:
    js=open(JS,encoding='utf-8').read()
    html=open(HTML,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'data-ordem="semana"' in html:
    print('PATCH-119 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2,'html'),('B',B1,B2,'js'),('C',C1,C2,'js'),('D',D1,D2,'js'),('E',E1,E2,'js')]
ck=[(n,(js if t=='js' else html).count(a)) for n,a,b,t in pares]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
shutil.copy2(HTML,HTML+'.bak_'+ts);print('Backup:',HTML+'.bak_'+ts)
for n,a,b,t in pares:
    if t=='js':js=js.replace(a,b)
    else:html=html.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
open(HTML,'w',encoding='utf-8').write(html)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    shutil.copy2(HTML+'.bak_'+ts,HTML)
    sys.exit(1)
print('PATCH-119 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
