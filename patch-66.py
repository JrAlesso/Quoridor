# PATCH-66: Classificacao - coroa do 1o lugar
# Acima da medalha do campeao do podio aparece uma coroa 👑
# flutuando, e o avatar do 1o lugar ganha um brilho dourado
# pulsante. So visual; dados e ordem nao mudam.
# Terceira rodada, item 5. Exige o patch-65.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');CS=os.path.join(R,'public','style.css')
A1="""return '<div class="podio-col '+cls+'" data-nome="'+p.n+'"><div class="podio-medalha">"""
A2="""return '<div class="podio-col '+cls+'" data-nome="'+p.n+'">'+(cls=='podio-1'?'<div class="podio-coroa">👑</div>':'')+'<div class="podio-medalha">"""
B1="""    .ranking-seta-desce{color:#e94560;font-weight:900;font-size:13px}"""
B2=B1+"""
    .podio-coroa{font-size:26px;line-height:1;margin-bottom:2px;animation:podio-coroa-flutua 1.6s ease-in-out infinite;filter:drop-shadow(0 0 6px rgba(255,215,0,0.8))}
    @keyframes podio-coroa-flutua{0%,100%{transform:translateY(0) rotate(-4deg)}50%{transform:translateY(-5px) rotate(4deg)}}
    .podio-1 .podio-avatar{animation:podio-campeao-brilho 1.6s ease-in-out infinite}
    @keyframes podio-campeao-brilho{0%,100%{box-shadow:0 0 0 2px #ffd700,0 0 10px rgba(255,215,0,0.45)}50%{box-shadow:0 0 0 3px #ffd700,0 0 22px rgba(255,215,0,0.9)}}"""
try:
    js=open(JS,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in cs:
    print('PATCH-66 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-66 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
