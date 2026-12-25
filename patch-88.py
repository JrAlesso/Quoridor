# PATCH-88: Correcoes da auditoria I21+I5+I4 - limpeza de telas
# Partida comecando atras de outra tela aberta (Skins, Titulos,
# Perfil...), lista da Classificacao atualizando escondida
# durante a partida e busca digitada voltando sozinha ao reabrir.
# Agora entrar na partida fecha todas as telas e desliga o tempo
# real da lista, e fechar a Classificacao cancela a busca
# pendente. Exige o patch-87.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function closeRanking(){desligarRankingTempoReal();"""
A2="""    function closeRanking(){clearTimeout(window.rankingBuscaTimer);desligarRankingTempoReal();"""
B1="""      ['win-overlay','config-overlay','stats-overlay','profile-overlay','history-overlay','titles-overlay','inspect-overlay','skins-overlay','ranks-overlay','medals-overlay','sala-overlay'].forEach(function(id) { document.getElementById(id).classList.remove('show'); });"""
B2="""      ['win-overlay','config-overlay','stats-overlay','profile-overlay','history-overlay','titles-overlay','inspect-overlay','skins-overlay','ranks-overlay','medals-overlay','sala-overlay','ranking-overlay'].forEach(function(id) { document.getElementById(id).classList.remove('show'); });"""
C1="""    function iniciarJogoOnline(salald, nomeJogador, data) {
      isOnlineMode = true;"""
C2="""    function iniciarJogoOnline(salald, nomeJogador, data) {
      if (typeof closeRanking === 'function') closeRanking();
      if (typeof hideAllOverlays === 'function') hideAllOverlays();
      isOnlineMode = true;"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in js:
    print('PATCH-88 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2)]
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
print('PATCH-88 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
