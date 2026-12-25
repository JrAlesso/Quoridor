# PATCH-112: Remover medalhas da Classificacao
# Sai a medalha da lista, a medalha do podio, as cores
# ouro/prata/bronze das linhas e todo o CSS disso, sem
# codigo morto. Posicao volta a ser so o numero. A coroa
# do 1o e a moldura do top 10 ficam. Exige o patch-111.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
CSS=os.path.join(R,'public','style.css')
A1="""var medalha=p.ordem===0?'🥇':p.ordem===1?'🥈':p.ordem===2?'🥉':'';h+='<div class="ranking-row'+(p.ordem<3?' ranking-top'+(p.ordem+1):'')+(p.ordem<10?' ranking-top10':'')+(eu?' ranking-eu':'')+'" data-nome="'+escHtml(p.n)+'"><span class="ranking-pos">'+(medalha||(p.pos+'º'))+'</span>'"""
A2="""h+='<div class="ranking-row'+(p.ordem<10?' ranking-top10':'')+(eu?' ranking-eu':'')+'" data-nome="'+escHtml(p.n)+'"><span class="ranking-pos">'+p.pos+'º</span>'"""
B1="""function bloco(p,cls,medalha){"""
B2="""function bloco(p,cls){"""
C1="""(cls=='podio-1'?'<div class="podio-coroa">👑</div>':'')+'<div class="podio-medalha">'+medalha+'</div>'+rankingAvatarHtml"""
C2="""(cls=='podio-1'?'<div class="podio-coroa">👑</div>':'')+rankingAvatarHtml"""
D1="""bloco(r[1],'podio-2','🥈')+bloco(r[0],'podio-1','🥇')+bloco(r[2],'podio-3','🥉')"""
D2="""bloco(r[1],'podio-2')+bloco(r[0],'podio-1')+bloco(r[2],'podio-3')"""
E1="""    .ranking-row.ranking-top1{background:linear-gradient(90deg,rgba(255,215,0,0.20),rgba(255,215,0,0.05));border:1px solid rgba(255,215,0,0.45);border-radius:10px}
    .ranking-row.ranking-top2{background:linear-gradient(90deg,rgba(192,192,192,0.18),rgba(192,192,192,0.04));border:1px solid rgba(192,192,192,0.40);border-radius:10px}
    .ranking-row.ranking-top3{background:linear-gradient(90deg,rgba(205,127,50,0.20),rgba(205,127,50,0.05));border:1px solid rgba(205,127,50,0.45);border-radius:10px}
    .ranking-top1 .ranking-pos,.ranking-top2 .ranking-pos,.ranking-top3 .ranking-pos{font-size:20px}
    .ranking-top1 .ranking-avatar{box-shadow:0 0 0 2px #ffd700}
    .ranking-top2 .ranking-avatar{box-shadow:0 0 0 2px #c0c0c0}
    .ranking-top3 .ranking-avatar{box-shadow:0 0 0 2px #cd7f32}
"""
E2=""
F1="""    .podio-medalha{font-size:22px;line-height:1}
"""
F2=""
G1="""    .ranking-list .ranking-row.ranking-top10:not(.ranking-top1):not(.ranking-top2):not(.ranking-top3):not(.ranking-eu){background:linear-gradient(90deg,rgba(212,163,115,0.13),rgba(212,163,115,0.03));border:1px solid rgba(212,163,115,0.50);border-radius:10px;box-shadow:inset 0 0 0 1px rgba(255,215,140,0.10)}
    .ranking-list .ranking-row.ranking-top10.ranking-top1:not(.ranking-eu),.ranking-list .ranking-row.ranking-top10.ranking-top2:not(.ranking-eu),.ranking-list .ranking-row.ranking-top10.ranking-top3:not(.ranking-eu){box-shadow:0 0 0 1px rgba(255,215,140,0.25),0 0 14px rgba(212,163,115,0.30)}
"""
G2="""    .ranking-list .ranking-row.ranking-top10:not(.ranking-eu){background:linear-gradient(90deg,rgba(212,163,115,0.13),rgba(212,163,115,0.03));border:1px solid rgba(212,163,115,0.50);border-radius:10px;box-shadow:inset 0 0 0 1px rgba(255,215,140,0.10)}
"""
try:
    js=open(JS,encoding='utf-8').read()
    css=open(CSS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'podio-medalha' not in js and '.ranking-row.ranking-top1{' not in css:
    print('PATCH-112 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2,'js'),('B',B1,B2,'js'),('C',C1,C2,'js'),('D',D1,D2,'js'),('E',E1,E2,'css'),('F',F1,F2,'css'),('G',G1,G2,'css')]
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
print('PATCH-112 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
print('style.css linhas:',len(css.splitlines()))
