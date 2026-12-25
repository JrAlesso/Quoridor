# PATCH-47: Classificacao - destaque mais forte da propria linha
# A linha do jogador logado ganha borda dourada, fundo mais forte e
# brilho leve, aparecendo mesmo dentro do top 3. So visual (CSS).
# Exige o patch-46 aplicado.
import sys,shutil,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
CS=os.path.join(R,'public','style.css')
A1="""    .pat-imortal{color:#ffffff;text-shadow:0 0 10px rgba(255,255,255,0.75)}"""
A2=A1+"""
    .ranking-list .ranking-row.ranking-eu{background:rgba(255,215,140,0.16);border:2px solid #d4a373;border-radius:10px;box-shadow:0 0 12px rgba(212,163,115,0.35)}"""
try:
    cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler public/style.css -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in cs:
    print('PATCH-47 ja aplicado. Nada foi alterado.');sys.exit(0)
print('A:',cs.count(A1))
if cs.count(A1)!=1:
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(CS,CS+'.bak_'+ts);print('Backup:',CS+'.bak_'+ts)
cs=cs.replace(A1,A2)
open(CS,'w',encoding='utf-8').write(cs)
print('PATCH-47 aplicado.')
