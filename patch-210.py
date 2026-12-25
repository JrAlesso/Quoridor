# PATCH-210: Botao agendamento opaco
# Troca o Assistir pelo Agendamento, opaco ate o dia.
# Exige o patch-207.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
opcoes=[
 "        btnAssistir.textContent=_agendamentoAberto?'🎟️ Agendar presença na plateia':'👀 Assistir a final ao vivo';",
 "        btnAssistir.textContent='🎟️ Agendar presença na plateia (100 lugares)';",
]
novo="""        btnAssistir.textContent=_agendamentoAberto?'🎟️ Agendar presença na plateia (100 lugares)':'🔒 Agendamento abre '+(_abreAgendamento?new Date(_abreAgendamento).toLocaleString('pt-BR',{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'}):'em breve');
        btnAssistir.style.opacity=_agendamentoAberto?'1':'0.45';"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'Agendamento abre' in js:
    print('PATCH-210 ja aplicado. Nada foi alterado.');sys.exit(0)
achou=[o for o in opcoes if js.count(o)==1]
print('A:',len(achou))
if len(achou)!=1:
    print('ERRO: o ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(achou[0],novo)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-210 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
