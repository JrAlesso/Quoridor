# PATCH-106: Quinta rodada 1 - bolinha verde de quem esta online
# O sinal de presenca vai pro documento publico do jogador a
# cada 30s (a sessao em si e privada pelas regras). Lista,
# podio e seu card mostram bolinha verde em quem esta logado,
# e o perfil mostra Status Online/Offline. Exige o patch-105.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
CSS=os.path.join(R,'public','style.css')
A1="""    function renderRanking(){"""
A2="""    function rankingOnline(p){return !!(p&&p.on&&Date.now()-p.on<70000);}
    function renderRanking(){"""
B1="""pcm:numSeguro(t.games)>=10?Math.min(1,numSeguro(t.wins)/numSeguro(t.games)):-1});"""
B2="""pcm:numSeguro(t.games)>=10?Math.min(1,numSeguro(t.wins)/numSeguro(t.games)):-1,on:numSeguro(a.lastSeenOnline)});"""
C1="""<span class="ranking-nome">'+escHtml(p.n)+(eu?' (você)':'')"""
C2="""<span class="ranking-nome">'+(rankingOnline(p)?'<span class="ranking-online-dot"></span>':'')+escHtml(p.n)+(eu?' (você)':'')"""
D1="""<div class="podio-nome">'+escHtml(p.n)+(eu?' (você)':'')"""
D2="""<div class="podio-nome">'+(rankingOnline(p)?'<span class="ranking-online-dot"></span>':'')+escHtml(p.n)+(eu?' (você)':'')"""
E1="""<span class="ranking-nome">'+escHtml(currentUser)+' (você)'"""
E2="""<span class="ranking-nome"><span class="ranking-online-dot"></span>'+escHtml(currentUser)+' (você)'"""
F1="""function dados(o){return[{label:'Nome',value:nome},{label:'Título',value:o.equippedTitle||'Recruta'}"""
F2="""function dados(o){return[{label:'Nome',value:nome},{label:'Status',value:(function(){if(typeof currentUser!='undefined'&&currentUser&&nome.toLowerCase()===currentUser.toLowerCase())return '🟢 Online';var j=(window._rankingJogadores||[]).filter(function(p){return p.n.toLowerCase()===nome.toLowerCase();});return j.length&&rankingOnline(j[0])?'🟢 Online':'⚪ Offline';})()},{label:'Título',value:o.equippedTitle||'Recruta'}"""
G1="""    .ranking-streak{color:#ff9f43;font-weight:900;font-size:13px}"""
G2="""    .ranking-streak{color:#ff9f43;font-weight:900;font-size:13px}
    .ranking-online-dot{display:inline-block;width:9px;height:9px;border-radius:50%;background:#2ecc71;box-shadow:0 0 6px #2ecc71;margin-right:6px;vertical-align:middle}"""
H1="""        db.collection('sessions').doc(window.currentUserId).set({
            lastSeen: Date.now()
        }, { merge: true }).catch(console.error);"""
H2="""        db.collection('sessions').doc(window.currentUserId).set({
            lastSeen: Date.now()
        }, { merge: true }).catch(console.error);
        // PRESENCA PUBLICA: bolinha verde na Classificacao.
        // A sessao e privada pelas regras, entao o sinal vai
        // pro documento do jogador, no maximo a cada 30s.
        if (firebase.auth().currentUser.uid === window.currentUserId && Date.now() - (window._presencaEm || 0) >= 30000) {
            window._presencaEm = Date.now();
            db.collection('users').doc(window.currentUserId).set({
                lastSeenOnline: Date.now()
            }, { merge: true }).catch(function(){});
        }"""
try:
    js=open(JS,encoding='utf-8').read()
    css=open(CSS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function rankingOnline(p){' in js:
    print('PATCH-106 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2,'js'),('B',B1,B2,'js'),('C',C1,C2,'js'),('D',D1,D2,'js'),('E',E1,E2,'js'),('F',F1,F2,'js'),('G',G1,G2,'css'),('H',H1,H2,'js')]
ck=[(n,(js if t=='js' else css).count(a)) for n,a,b,t in pares]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
shutil.copy2(CSS,CSS+'.bak_'+ts);print('Backup:',CSS+'.bak_'+ts)
for n,a,b,t in pares:
    if t=='js':js=js.replace(a,b)
    else:css=css.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
open(CSS,'w',encoding='utf-8').write(css)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    shutil.copy2(CSS+'.bak_'+ts,CSS)
    sys.exit(1)
print('PATCH-106 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
