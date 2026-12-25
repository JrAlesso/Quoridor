# PATCH-69: Classificacao - tirar a animacao de entrada
# Remove o bloco de CSS dos patches 67/68. As linhas e o podio
# voltam a aparecer direto, sem deslizar. So visual (CSS).
# Exige o patch-68.
import sys,shutil,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
CS=os.path.join(R,'public','style.css')
A1="""    .ranking-list .ranking-row{animation:ranking-entra 0.7s cubic-bezier(0.22,1,0.36,1) both}
    .ranking-list .ranking-row:nth-child(2){animation-delay:0.07s}
    .ranking-list .ranking-row:nth-child(3){animation-delay:0.14s}
    .ranking-list .ranking-row:nth-child(4){animation-delay:0.21s}
    .ranking-list .ranking-row:nth-child(5){animation-delay:0.28s}
    .ranking-list .ranking-row:nth-child(6){animation-delay:0.35s}
    .ranking-list .ranking-row:nth-child(7){animation-delay:0.42s}
    .ranking-list .ranking-row:nth-child(8){animation-delay:0.49s}
    .ranking-list .ranking-row:nth-child(9){animation-delay:0.56s}
    .ranking-list .ranking-row:nth-child(10){animation-delay:0.63s}
    .ranking-list .ranking-row:nth-child(n+11){animation-delay:0.70s}
    .podio-col{animation:ranking-entra 0.8s cubic-bezier(0.22,1,0.36,1) both}
    .podio-2{animation-delay:0.12s}
    .podio-3{animation-delay:0.24s}
    @keyframes ranking-entra{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:translateY(0)}}
"""
A2=""
try:
    cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler public/style.css -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'ranking-entra' not in cs:
    print('PATCH-69 ja aplicado. Nada foi alterado.');sys.exit(0)
print('A:',cs.count(A1))
if cs.count(A1)!=1:
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(CS,CS+'.bak_'+ts);print('Backup:',CS+'.bak_'+ts)
cs=cs.replace(A1,A2)
open(CS,'w',encoding='utf-8').write(cs)
print('PATCH-69 aplicado. Animacao removida.')
