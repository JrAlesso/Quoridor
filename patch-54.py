# PATCH-54: Classificacao - podio do top 3
# Acima da lista aparece um podio: 2o a esquerda, 1o no centro
# mais alto, 3o a direita, com medalha, avatar, nome e o valor da
# aba atual (ELO/vitorias/nivel). Some durante a busca. Exige o 53.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');HT=os.path.join(R,'public','index.html');CS=os.path.join(R,'public','style.css')
A1="""for(var k=0;k<r.length;k++)r[k].pos=k+1;"""
A2=A1+"""renderRankingPodio(r);"""
B1="""function renderRankingEu(){"""
B2="""function renderRankingPodio(r){var c=document.getElementById('ranking-podio');if(!c)return;if((window.rankingBusca||'').trim()||!r.length){c.style.display='none';return;}var ordem=window.rankingOrdem||'elo';function valor(p){return ordem=='vitorias'?p.v+'V':ordem=='nivel'?'Nv '+p.nv:p.e+' ELO';}function bloco(p,cls,medalha){if(!p)return '<div class="podio-col '+cls+'"></div>';var eu=typeof currentUser!='undefined'&&currentUser&&p.n===currentUser;return '<div class="podio-col '+cls+'"><div class="podio-medalha">'+medalha+'</div><div class="podio-avatar'+(eu?' podio-eu':'')+'">'+p.n.charAt(0).toUpperCase()+'</div><div class="podio-nome">'+p.n+(eu?' (você)':'')+'</div><div class="podio-valor">'+valor(p)+'</div><div class="podio-bloco">'+p.pos+'º</div></div>';}c.innerHTML='<div class="podio">'+bloco(r[1],'podio-2','🥈')+bloco(r[0],'podio-1','🥇')+bloco(r[2],'podio-3','🥉')+'</div>';c.style.display='block';}
    function renderRankingEu(){"""
C1="""<div class="ranking-list" id="ranking-list"></div>"""
C2="""<div id="ranking-podio" style="display:none"></div>"""+C1
D1="""    #ranking-busca:focus{border-color:#d4a373}"""
D2=D1+"""
    #ranking-podio{margin:0 0 14px}
    .podio{display:flex;align-items:flex-end;justify-content:center;gap:10px}
    .podio-col{flex:1;max-width:110px;display:flex;flex-direction:column;align-items:center;text-align:center}
    .podio-medalha{font-size:22px;line-height:1}
    .podio-avatar{width:46px;height:46px;border-radius:50%;background:rgba(255,215,140,0.14);display:flex;align-items:center;justify-content:center;font-weight:900;font-size:19px;color:#f0e6d3;margin:5px 0 4px}
    .podio-1 .podio-avatar{width:56px;height:56px;font-size:23px;box-shadow:0 0 0 2px #ffd700}
    .podio-2 .podio-avatar{box-shadow:0 0 0 2px #c0c0c0}
    .podio-3 .podio-avatar{box-shadow:0 0 0 2px #cd7f32}
    .podio-avatar.podio-eu{box-shadow:0 0 0 2px #d4a373,0 0 12px rgba(212,163,115,0.5)}
    .podio-nome{font-weight:800;color:#f0e6d3;font-size:13px;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
    .podio-valor{color:#ffd700;font-weight:800;font-size:12px;margin:1px 0 6px}
    .podio-bloco{width:100%;border-radius:8px 8px 0 0;font-weight:900;color:#2a2118;display:flex;align-items:flex-start;justify-content:center;padding-top:5px}
    .podio-1 .podio-bloco{height:52px;background:linear-gradient(180deg,#ffd700,#d4a017)}
    .podio-2 .podio-bloco{height:38px;background:linear-gradient(180deg,#e8e8e8,#a8a8a8)}
    .podio-3 .podio-bloco{height:28px;background:linear-gradient(180deg,#e09a52,#a05a24)}"""
try:
    js=open(JS,encoding='utf-8').read();ht=open(HT,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in ht and D2 in cs:
    print('PATCH-54 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',js.count(B1)),('C',ht.count(C1)),('D',cs.count(D1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in(JS,HT,CS):shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2);ht=ht.replace(C1,C2);cs=cs.replace(D1,D2)
open(JS,'w',encoding='utf-8').write(js);open(HT,'w',encoding='utf-8').write(ht);open(CS,'w',encoding='utf-8').write(cs)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in(JS,HT,CS):shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-54 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
