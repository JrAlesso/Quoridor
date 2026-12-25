# PATCH-76: Classificacao - tirar bolinhas do card fixo
# Remove a linha "Ultimas partidas" do card fixo da propria
# posicao. As bolinhas continuam no cartao do jogador, ao tocar
# pra ver o perfil de alguem. Exige o patch-75.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');CS=os.path.join(R,'public','style.css')
A1="""📤 Compartilhar minha posição</button>'+(ultimasBolinhas(s)!=='—'?'<div class="ranking-ultimas">Últimas partidas: '+ultimasBolinhas(s)+'</div>':'')+'';c.style.display='block';"""
A2="""📤 Compartilhar minha posição</button>';c.style.display='block';"""
B1="""
    .ranking-ultimas{text-align:center;color:#b8a99a;font-size:12px;font-weight:700;margin-top:10px;letter-spacing:2px}"""
B2=""
try:
    js=open(JS,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and 'ranking-ultimas' not in cs:
    print('PATCH-76 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-76 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
