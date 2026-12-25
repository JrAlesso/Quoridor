# PATCH-97: Auditorias I11+I12+I13 - ajustes do perfil
# Patente maxima e maior sequencia nunca aparecem menores que o
# atual; o perfil busca o jogador direto pelo documento dele
# (sem depender do cadastro de nomes); e tocar no seu card fixo
# abre o seu perfil, igual tocar em qualquer jogador.
# Exige o patch-96.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""function conquistas(o){var b=[];var w=o.wins||0,ms=o.maxStreak||0,g=o.games||0,mr=o.maxRankPoints||0,tw=o.totalWalls||0;"""
A2="""function conquistas(o){var b=[];var w=numSeguro(o.wins),ms=Math.max(numSeguro(o.maxStreak),numSeguro(o.streak)),g=numSeguro(o.games),mr=Math.max(numSeguro(o.maxRankPoints),numSeguro(o.rankPoints)),tw=numSeguro(o.totalWalls);"""
B1="""r.push({n:String(a.username||d.id),e:numSeguro(t.rankPoints)"""
B2="""r.push({uid:d.id,n:String(a.username||d.id),e:numSeguro(t.rankPoints)"""
C1="""db.collection('usernames').doc(nome.toLowerCase()).get().then(function(nickDoc){if(!nickDoc.exists){render([{label:'Nome',value:nome},{label:'Status',value:'❌ Usuário não encontrado'}]);return null;}return db.collection('users').doc(nickDoc.data().uid).get();})"""
C2="""(function(){var _jog=(window._rankingJogadores||[]).filter(function(p){return p.n.toLowerCase()===nome.toLowerCase();});if(_jog.length&&_jog[0].uid)return db.collection('users').doc(_jog[0].uid).get();return db.collection('usernames').doc(nome.toLowerCase()).get().then(function(nickDoc){if(!nickDoc.exists){render([{label:'Nome',value:nome},{label:'Status',value:'❌ Usuário não encontrado'}]);return null;}var _nd=nickDoc.data()||{};return db.collection('users').doc(_nd.uid||_nd.userId).get();});})()"""
D1="""c.innerHTML='<div class="ranking-row"><span class="ranking-pos">'"""
D2="""c.innerHTML='<div class="ranking-row" data-nome="'+escHtml(currentUser)+'"><span class="ranking-pos">'"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'uid:d.id,n:String(a.username' in js:
    print('PATCH-97 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2)]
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
print('PATCH-97 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
