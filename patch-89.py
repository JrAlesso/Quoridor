# PATCH-89: Correcoes da auditoria Q1+Q2+I7+I10 - blindagem de dados
# Nome/titulo/stats entravam crus no HTML da Classificacao e do
# perfil, e um jogador com dado fora do formato (numero como
# texto, historico quebrado) derrubava a tela de todo mundo.
# Agora nome/titulo sao escapados, numeros sao convertidos com
# seguranca, aproveitamento tem teto de 100% e o perfil monta as
# linhas como texto, sem HTML cru. Exige o patch-88.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function renderRanking(){"""
A2="""    function escHtml(v){return String(v==null?'':v).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');}
    function numSeguro(v){var n=Number(v);return isFinite(n)?n:0;}
    function renderRanking(){"""
B1="""r.push({n:a.username||d.id,e:typeof t.rankPoints=='number'?t.rankPoints:0,v:t.wins||0,nv:t.level||1,j:t.games||0,sk:t.equippedSkin||'classic',tt:t.equippedTitle||'Recruta',st:t.streak||0,pc:t.games?(t.wins/t.games):0});"""
B2="""r.push({n:String(a.username||d.id),e:numSeguro(t.rankPoints),v:numSeguro(t.wins),nv:numSeguro(t.level)||1,j:numSeguro(t.games),sk:String(t.equippedSkin||'classic'),tt:String(t.equippedTitle||'Recruta'),st:numSeguro(t.streak),pc:numSeguro(t.games)?Math.min(1,numSeguro(t.wins)/numSeguro(t.games)):0});"""
C1="""data-nome="'+p.n+'"><span class="ranking-pos">"""
C2="""data-nome="'+escHtml(p.n)+'"><span class="ranking-pos">"""
D1="""<span class="ranking-nome">'+p.n+(eu?' (você)':'')"""
D2="""<span class="ranking-nome">'+escHtml(p.n)+(eu?' (você)':'')"""
E1="""<span class="ranking-titulo">'+p.tt+'</span>"""
E2="""<span class="ranking-titulo">'+escHtml(p.tt)+'</span>"""
F1="""+(p.j?Math.round(p.v/p.j*100):0)+'% • Nv '+p.nv"""
F2="""+Math.round(p.pc*100)+'% • Nv '+p.nv"""
G1="""if(!skin)return '<span class="'+classe+'">'+nome.charAt(0).toUpperCase()+'</span>';"""
G2="""if(!skin)return '<span class="'+classe+'">'+escHtml(String(nome||'?').charAt(0).toUpperCase())+'</span>';"""
H1="""data-nome="'+p.n+'">'+(cls=='podio-1'"""
H2="""data-nome="'+escHtml(p.n)+'">'+(cls=='podio-1'"""
I1="""<div class="podio-nome">'+p.n+(eu?' (você)':'')+'</div>"""
I2="""<div class="podio-nome">'+escHtml(p.n)+(eu?' (você)':'')+'</div>"""
J1="""ordem=='aproveitamento'?(p.j?Math.round(p.v/p.j*100):0)+'%':p.e+' ELO'"""
J2="""ordem=='aproveitamento'?Math.round(p.pc*100)+'%':p.e+' ELO'"""
K1="""<span class="ranking-nome">'+currentUser+' (você)'"""
K2="""<span class="ranking-nome">'+escHtml(currentUser)+' (você)'"""
L1="""<span class="ranking-titulo">'+(s.equippedTitle||'Recruta')+'</span>"""
L2="""<span class="ranking-titulo">'+escHtml(s.equippedTitle||'Recruta')+'</span>"""
M1="""it.innerHTML='<span class="label">'+arr[i].label+'</span><span class="value">'+arr[i].value+'</span>';content.appendChild(it);"""
M2="""var lb=document.createElement('span');lb.className='label';lb.textContent=arr[i].label;var vl=document.createElement('span');vl.className='value';vl.textContent=arr[i].value;it.appendChild(lb);it.appendChild(vl);content.appendChild(it);"""
N1="""{label:'Patente',value:typeof getRank=='function'?getRank(o.rankPoints):''},{label:'Nível',value:o.level||1},{label:'Partidas',value:o.games||0},{label:'Vitórias',value:o.wins||0},{label:'Derrotas',value:o.losses||0},{label:'Taxa de vitórias',value:(o.games>0?((o.wins/o.games)*100).toFixed(1)+'%':'0%')},{label:'Pontos (ELO)',value:(o.rankPoints||0).toFixed(1)}"""
N2="""{label:'Patente',value:typeof getRank=='function'?getRank(numSeguro(o.rankPoints)):''},{label:'Nível',value:numSeguro(o.level)||1},{label:'Partidas',value:numSeguro(o.games)},{label:'Vitórias',value:numSeguro(o.wins)},{label:'Derrotas',value:numSeguro(o.losses)},{label:'Taxa de vitórias',value:(numSeguro(o.games)>0?Math.min(100,(numSeguro(o.wins)/numSeguro(o.games))*100).toFixed(1)+'%':'0%')},{label:'Pontos (ELO)',value:numSeguro(o.rankPoints).toFixed(1)}"""
O1="""function ultimasBolinhas(o){var h=(o&&o.history)||[];"""
O2="""function ultimasBolinhas(o){var h=(o&&Array.isArray(o.history))?o.history.filter(function(x){return x&&typeof x==='object';}):[];"""
P1="""document.getElementById('inspect-card').classList.remove('rotated');document.getElementById('inspect-overlay').classList.add('show');"""
P2="""content.innerHTML='';document.getElementById('inspect-card').classList.remove('rotated');document.getElementById('inspect-overlay').classList.add('show');"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function escHtml(v){' in js:
    print('PATCH-89 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2),('F',F1,F2),('G',G1,G2),('H',H1,H2),('I',I1,I2),('J',J1,J2),('K',K1,K2),('L',L1,L2),('M',M1,M2),('N',N1,N2),('O',O1,O2),('P',P1,P2)]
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
print('PATCH-89 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
