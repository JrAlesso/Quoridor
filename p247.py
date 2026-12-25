# PATCH-247: Arena placar amarrado a sala finalizada uso unico
# Vencedor grava placarSalas=[...antigas, salaId] junto do placar;
# regras fase5 conferem sala finalizada entre finalistas, criada
# apos o fim da temporada, e recusam repetir/alternar sala contada.
# Congelamento limpa placarSalas/campeao e volta a acontecer apos
# o reset da virada (status aguardando_fim, temporada ja nova).
# Ordem segura: aplicar/publicar este patch ANTES das regras fase5
# (fase4 aceita o campo novo? nao: affectedKeys fase4 so placar/
# campeao/status -> placar nao grava ate a fase5; janela curta,
# publicar regras logo em seguida e testar a final).
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
PARES=[
('A',
"                      await db.collection('config').doc('arena').set({placar:_placar,campeao:_campeao,status:_campeao?'encerrada':_ar.status},{merge:true});",
"""                      var _salaPlacar=salaAtual||window._salaFinalId;
                      var _placarSalas=Array.isArray(_ar.placarSalas)?_ar.placarSalas.slice():[];
                      if(_salaPlacar&&_placarSalas.indexOf(_salaPlacar)<0)_placarSalas.push(_salaPlacar);
                      await db.collection('config').doc('arena').set({placar:_placar,campeao:_campeao,status:_campeao?'encerrada':_ar.status,placarSalas:_placarSalas},{merge:true});"""),
('B',
"            if(atual.temporada===_t.numero)return;",
"            if(atual.temporada===_t.numero&&atual.finalista1&&atual.finalista2)return;"),
('C',
"              placar:[0,0],criadoEm:Date.now()",
"              placar:[0,0],placarSalas:[],campeao:null,criadoEm:Date.now()"),
('D',
"status:'aguardando_fim',placar:[0,0],torcida1:[],torcida2:[],plateia:[]",
"status:'aguardando_fim',placar:[0,0],placarSalas:[],torcida1:[],torcida2:[],plateia:[]"),
]
js=open(JS,encoding='utf-8').read()
if 'placarSalas:_placarSalas' in js:
    print('PATCH-247 ja aplicado. Nada foi alterado.');sys.exit(0)
for n,a,b in PARES: print(n+':',js.count(a))
if not all(js.count(a)==1 for n,a,b in PARES):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in PARES: js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    shutil.copy2(JS+'.bak_'+ts,JS);print('ERRO sintaxe, restaurado');sys.exit(1)
print('PATCH-247 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
