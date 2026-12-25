# PATCH-48: Classificacao - cabecalho com total de jogadores
# Embaixo do titulo aparece "Top 100 - N jogadores", contando todas
# as contas (consulta de contagem do Firestore, barata). Se a
# contagem falhar, fica so "Top 100". Exige o patch-47 aplicado.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');HT=os.path.join(R,'public','index.html');CS=os.path.join(R,'public','style.css')
A1="""function renderRanking(){var l=document.getElementById('ranking-list');if(!l)return;"""
A2="""function renderRanking(){var l=document.getElementById('ranking-list');if(!l)return;var sub=document.getElementById('ranking-subtitulo');if(sub)sub.textContent='Top 100';db.collection('users').count().get().then(function(c){var t=c.data().count;if(sub)sub.textContent='Top 100 • '+t+(t===1?' jogador':' jogadores');}).catch(function(){});"""
B1="""<h2>CLASSIFICAÇÃO <button class="close-btn" id="ranking-close">✕</button></h2>"""
B2="""<h2>CLASSIFICAÇÃO <button class="close-btn" id="ranking-close">✕</button></h2><div class="ranking-subtitulo" id="ranking-subtitulo">Top 100</div>"""
C1="""    .ranking-list .ranking-row.ranking-eu{background:rgba(255,215,140,0.16);border:2px solid #d4a373;border-radius:10px;box-shadow:0 0 12px rgba(212,163,115,0.35)}"""
C2=C1+"""
    .ranking-subtitulo{text-align:center;color:#b8a99a;font-size:13px;font-weight:700;letter-spacing:0.4px;margin:-4px 0 12px}"""
try:
    js=open(JS,encoding='utf-8').read();ht=open(HT,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in ht and C2 in cs:
    print('PATCH-48 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',ht.count(B1)),('C',cs.count(C1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in(JS,HT,CS):shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
js=js.replace(A1,A2);ht=ht.replace(B1,B2);cs=cs.replace(C1,C2)
open(JS,'w',encoding='utf-8').write(js);open(HT,'w',encoding='utf-8').write(ht);open(CS,'w',encoding='utf-8').write(cs)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in(JS,HT,CS):shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-48 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
