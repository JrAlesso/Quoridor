# -*- coding: utf-8 -*-
"""
Adiciona a secao "functions" no firebase.json, sem mexer em nada do
que ja existe (hosting, cache, etc).

Por que: o erro "No targets in firebase.json match '--only functions'"
acontece porque o firebase.json so tem "hosting". Sem a secao
"functions" o Firebase nao sabe que existe a pasta functions/.

Uso:  python3 fix-firebase-json-functions.py firebase.json
"""

import sys, json, shutil, datetime

ARQ = sys.argv[1] if len(sys.argv) > 1 else 'firebase.json'

def main():
    try:
        data = json.load(open(ARQ, encoding='utf-8'))
    except Exception as e:
        print('ERRO: nao consegui ler', ARQ, '-', e)
        sys.exit(1)
    if 'functions' in data:
        print('A secao "functions" ja existe. Nada foi alterado.')
        print('Conteudo atual:', json.dumps(data.get('functions')))
        return
    bak = ARQ + '.bak_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    shutil.copy2(ARQ, bak)
    print('Backup:', bak)
    data['functions'] = [{'source': 'functions', 'codebase': 'default'}]
    open(ARQ, 'w', encoding='utf-8').write(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
    # Valida o JSON escrito
    json.load(open(ARQ, encoding='utf-8'))
    print('Adicionada a secao "functions". JSON valido.')
    print('Hosting continua la:', 'hosting' in data)

if __name__ == '__main__':
    main()
