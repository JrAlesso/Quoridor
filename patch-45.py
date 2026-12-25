# PATCH-45: Classificacao - top 3 com medalha e cor
# 1o ouro, 2o prata, 3o bronze: medalha no lugar da posicao,
# fundo da linha e anel do avatar na cor. So visual; dados e
# ordem nao mudam. Exige o patch-44 aplicado.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');CS=os.path.join(R,'public','style.css')
A1="""h+='<div class="ranking-row'+(eu?' ranking-eu':'')+'"><span class="ranking-pos">'+(i+1)+'º</span><span class="ranking-avatar">'+p.n.charAt(0).toUpperCase()+'</span><span class="ranking-info"><span class="ranking-nome">'+p.n+(eu?' (você)':'')+'</span><span class="ranking-sub">'+(pat?pat+' • ':'')+p.v+'V • Nv '+p.nv+'</span></span><span class="ranking-elo">'+p.e+'<span class="ranking-elo-label"> ELO</span></span></div>';"""
A2="""var medalha=i===0?'🥇':i===1?'🥈':i===2?'🥉':'';h+='<div class="ranking-row'+(i<3?' ranking-top'+(i+1):'')+(eu?' ranking-eu':'')+'"><span class="ranking-pos">'+(medalha||((i+1)+'º'))+'</span><span class="ranking-avatar">'+p.n.charAt(0).toUpperCase()+'</span><span class="ranking-info"><span class="ranking-nome">'+p.n+(eu?' (você)':'')+'</span><span class="ranking-sub">'+(pat?pat+' • ':'')+p.v+'V • Nv '+p.nv+'</span></span><span class="ranking-elo">'+p.e+'<span class="ranking-elo-label"> ELO</span></span></div>';"""
B1="""    .ranking-elo-label{font-size:11px;color:#b8a99a;font-weight:700}"""
B2="""    .ranking-elo-label{font-size:11px;color:#b8a99a;font-weight:700}
    .ranking-row.ranking-top1{background:linear-gradient(90deg,rgba(255,215,0,0.20),rgba(255,215,0,0.05));border:1px solid rgba(255,215,0,0.45);border-radius:10px}
    .ranking-row.ranking-top2{background:linear-gradient(90deg,rgba(192,192,192,0.18),rgba(192,192,192,0.04));border:1px solid rgba(192,192,192,0.40);border-radius:10px}
    .ranking-row.ranking-top3{background:linear-gradient(90deg,rgba(205,127,50,0.20),rgba(205,127,50,0.05));border:1px solid rgba(205,127,50,0.45);border-radius:10px}
    .ranking-top1 .ranking-pos,.ranking-top2 .ranking-pos,.ranking-top3 .ranking-pos{font-size:20px}
    .ranking-top1 .ranking-avatar{box-shadow:0 0 0 2px #ffd700}
    .ranking-top2 .ranking-avatar{box-shadow:0 0 0 2px #c0c0c0}
    .ranking-top3 .ranking-avatar{box-shadow:0 0 0 2px #cd7f32}"""
try:
    js=open(JS,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in cs:
    print('PATCH-45 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',cs.count(B1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in(JS,CS):shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
js=js.replace(A1,A2);cs=cs.replace(B1,B2)
open(JS,'w',encoding='utf-8').write(js);open(CS,'w',encoding='utf-8').write(cs)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in(JS,CS):shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-45 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
