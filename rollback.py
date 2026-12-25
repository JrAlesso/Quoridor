# ROLLBACK: volta cliente p/ antes da auditoria da noite (ate patch-235)
# Uso: baixar script-rollback-antes-auditoria-235.js p/ pasta do jogo
#      com nome script-rollback.js e rodar: python3 rollback.py
import os, shutil, subprocess, datetime, sys
novo = 'script-rollback.js'
if not os.path.exists(novo):
    print('ERRO: script-rollback.js nao encontrado nesta pasta.'); sys.exit(1)
js = open(novo, encoding='utf-8').read()
print('rollback linhas:', len(js.splitlines()))
if 'natal_noel' not in js or 'configJogo' in js:
    print('ERRO: arquivo nao e o rollback esperado. Nada alterado.'); sys.exit(1)
ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for alvo in ['script.js', os.path.join('public', 'script.js')]:
    if os.path.exists(alvo):
        shutil.copy2(alvo, alvo + '.bak_rollback_' + ts)
        print('Backup:', alvo + '.bak_rollback_' + ts)
shutil.copy2(novo, 'script.js')
if os.path.isdir('public'):
    shutil.copy2(novo, os.path.join('public', 'script.js'))
r = subprocess.run(['node', '--check', 'script.js'])
print('node --check:', 'OK' if r.returncode == 0 else 'FALHOU')
print('ROLLBACK aplicado. script.js linhas:', len(js.splitlines()))
