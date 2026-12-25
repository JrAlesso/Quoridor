# PATCH-44: Classificacao - reorganiza as linhas (visual)
# Cada jogador em duas linhas: posicao, avatar com a inicial, nome
# grande em cima, patente/vitorias/nivel embaixo, ELO grande na
# direita. So visual; dados e ordem nao mudam.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');CS=os.path.join(R,'public','style.css')
A1="""h+='<div class="ranking-row'+(eu?' ranking-eu':'')+'"><span class="ranking-pos">'+(i+1)+'º</span><span class="ranking-nome">'+p.n+(eu?' (você)':'')+'</span><span class="ranking-pat">'+pat+'</span><span class="ranking-elo">'+p.e+' ELO</span><span class="ranking-det">'+p.v+'V • Nv '+p.nv+'</span></div>';"""
A2="""h+='<div class="ranking-row'+(eu?' ranking-eu':'')+'"><span class="ranking-pos">'+(i+1)+'º</span><span class="ranking-avatar">'+p.n.charAt(0).toUpperCase()+'</span><span class="ranking-info"><span class="ranking-nome">'+p.n+(eu?' (você)':'')+'</span><span class="ranking-sub">'+(pat?pat+' • ':'')+p.v+'V • Nv '+p.nv+'</span></span><span class="ranking-elo">'+p.e+'<span class="ranking-elo-label"> ELO</span></span></div>';"""
B1="""    .ranking-row{display:flex;align-items:center;gap:8px;padding:10px 8px;border-bottom:1px solid rgba(255,215,140,0.08);font-size:14px}
    .ranking-row.ranking-eu{background:rgba(255,215,140,0.12);border-radius:8px}
    .ranking-pos{font-weight:900;color:#d4a373;min-width:28px}
    .ranking-nome{font-weight:700;flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
    .ranking-pat{color:#b8a99a;font-size:12px}
    .ranking-elo{font-weight:900;color:#ffd700}
    .ranking-det{color:#b8a99a;font-size:12px}"""
B2="""    .ranking-row{display:flex;align-items:center;gap:10px;padding:10px 8px;border-bottom:1px solid rgba(255,215,140,0.08)}
    .ranking-row.ranking-eu{background:rgba(255,215,140,0.12);border-radius:10px}
    .ranking-pos{font-weight:900;color:#d4a373;min-width:30px;text-align:center;font-size:15px}
    .ranking-avatar{width:38px;height:38px;border-radius:50%;background:linear-gradient(135deg,#8b5e34,#d4a373);color:#1a120b;font-weight:900;font-size:17px;display:flex;align-items:center;justify-content:center;flex-shrink:0}
    .ranking-info{flex:1;display:flex;flex-direction:column;gap:2px;overflow:hidden}
    .ranking-nome{font-weight:800;font-size:15px;color:#f0e6d3;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
    .ranking-sub{color:#b8a99a;font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
    .ranking-elo{font-weight:900;color:#ffd700;font-size:16px;text-align:right;flex-shrink:0}
    .ranking-elo-label{font-size:11px;color:#b8a99a;font-weight:700}"""
try:
    js=open(JS,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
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
print('PATCH-44 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
