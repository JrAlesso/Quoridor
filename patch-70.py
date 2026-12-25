# PATCH-70: Classificacao - compartilhar posicao
# Botao no card fixo: abre o compartilhamento do celular com um
# texto pronto da sua posicao, ELO e patente, com o link do jogo.
# Sem compartilhamento, copia o texto. Terceira rodada, item 7.
# Exige o patch-69.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');CS=os.path.join(R,'public','style.css')
A1="""</span></div>';c.style.display='block';pintarSkinsRanking(c);"""
A2="""</span></div><button class="ranking-compartilhar" onclick="compartilharPosicao('+pos+','+elo+')">📤 Compartilhar minha posição</button>';c.style.display='block';pintarSkinsRanking(c);"""
B1="""function openInspectRanking(nome){"""
B2="""function compartilharPosicao(pos,elo){var pat=typeof obterPatente=='function'?obterPatente(elo).nomeCompleto:'';var texto='🏆 Estou em '+pos+'º lugar no Quoridor Online com '+elo+' ELO'+(pat?' ('+pat+')':'')+'! Joga comigo: https://quoridor-online-2823d.web.app';if(navigator.share){navigator.share({text:texto}).catch(function(){});}else if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(texto).then(function(){alert('Texto copiado! Cola onde quiser compartilhar.');}).catch(function(){alert(texto);});}else{alert(texto);}}
    function openInspectRanking(nome){"""
C1="""    @keyframes podio-campeao-brilho{0%,100%{box-shadow:0 0 0 2px #ffd700,0 0 10px rgba(255,215,0,0.45)}50%{box-shadow:0 0 0 3px #ffd700,0 0 22px rgba(255,215,0,0.9)}}"""
C2=C1+"""
    .ranking-compartilhar{display:block;margin:12px auto 2px;background:rgba(255,215,140,0.10);border:1px solid rgba(255,215,0,0.45);border-radius:999px;color:#ffd700;font-size:13px;font-weight:800;padding:9px 18px;cursor:pointer}
    .ranking-compartilhar:active{transform:scale(0.97)}"""
try:
    js=open(JS,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in cs:
    print('PATCH-70 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',js.count(B1)),('C',cs.count(C1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in(JS,CS):shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2);cs=cs.replace(C1,C2)
open(JS,'w',encoding='utf-8').write(js);open(CS,'w',encoding='utf-8').write(cs)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in(JS,CS):shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-70 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
