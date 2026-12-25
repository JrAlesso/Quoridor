# PATCH-231: Skins de Natal na aba Eventos
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      { id: 'espectral', nome: 'Espectral', forma: 'circle', cor1: '#ffffff', cor2: '#d3d3d3', preco: 9000, raridade: 'rara', efeito: 'spectral', categoria: 'raras' }
    ];"""
A2="""      { id: 'espectral', nome: 'Espectral', forma: 'circle', cor1: '#ffffff', cor2: '#d3d3d3', preco: 9000, raridade: 'rara', efeito: 'spectral', categoria: 'raras' },
      // Eventos — Natal
      { id: 'natal_noel', nome: 'Papai Noel', forma: 'circle', cor1: '#c62828', cor2: '#7f1d1d', preco: 2000, categoria: 'eventos', emoji: '🎅' },
      { id: 'natal_arvore', nome: 'Árvore de Natal', forma: 'circle', cor1: '#1b7a43', cor2: '#0b3d22', preco: 2000, categoria: 'eventos', emoji: '🎄' },
      { id: 'natal_neve', nome: 'Boneco de Neve', forma: 'circle', cor1: '#ffffff', cor2: '#bcd8f0', preco: 2000, categoria: 'eventos', emoji: '⛄' }
    ];"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'natal_noel' in js:
    print('PATCH-231 ja aplicado. Nada foi alterado.');sys.exit(0)
print('A:',js.count(A1))
if js.count(A1)!=1:
    print('ERRO: o ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(A1,A2)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-231 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
