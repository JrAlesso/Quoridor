# PATCH-67: Classificacao - animacao de entrada
# As linhas da lista entram deslizando de leve, uma atras da outra,
# e o podio sobe junto. So visual (CSS). Terceira rodada, item 6.
# Exige o patch-66.
import sys,shutil,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
CS=os.path.join(R,'public','style.css')
A1="""    @keyframes podio-campeao-brilho{0%,100%{box-shadow:0 0 0 2px #ffd700,0 0 10px rgba(255,215,0,0.45)}50%{box-shadow:0 0 0 3px #ffd700,0 0 22px rgba(255,215,0,0.9)}}"""
A2=A1+"""
    .ranking-list .ranking-row{animation:ranking-entra 0.35s ease both}
    .ranking-list .ranking-row:nth-child(2){animation-delay:0.04s}
    .ranking-list .ranking-row:nth-child(3){animation-delay:0.08s}
    .ranking-list .ranking-row:nth-child(4){animation-delay:0.12s}
    .ranking-list .ranking-row:nth-child(5){animation-delay:0.16s}
    .ranking-list .ranking-row:nth-child(6){animation-delay:0.20s}
    .ranking-list .ranking-row:nth-child(7){animation-delay:0.24s}
    .ranking-list .ranking-row:nth-child(8){animation-delay:0.28s}
    .ranking-list .ranking-row:nth-child(9){animation-delay:0.32s}
    .ranking-list .ranking-row:nth-child(10){animation-delay:0.36s}
    .ranking-list .ranking-row:nth-child(n+11){animation-delay:0.40s}
    .podio-col{animation:ranking-entra 0.45s ease both}
    .podio-2{animation-delay:0.08s}
    .podio-3{animation-delay:0.16s}
    @keyframes ranking-entra{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}"""
try:
    cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler public/style.css -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in cs:
    print('PATCH-67 ja aplicado. Nada foi alterado.');sys.exit(0)
print('A:',cs.count(A1))
if cs.count(A1)!=1:
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(CS,CS+'.bak_'+ts);print('Backup:',CS+'.bak_'+ts)
cs=cs.replace(A1,A2)
open(CS,'w',encoding='utf-8').write(cs)
print('PATCH-67 aplicado.')
