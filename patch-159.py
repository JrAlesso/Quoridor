# PATCH-159: Senha da sala embaralhada
# Banco guarda so o codigo embaralhado com sal da sala,
# nunca a senha legivel. Sala antiga continua entrando.
# Exige o patch-158.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function criarSala(nomeJogador, senha, nomeSala, desafioPara) {"""
A2="""    function hashSenhaSala(senha, sal) {
      var str = String(sal || '') + '|' + String(senha || '');
      var h1 = 0xdeadbeef, h2 = 0x41c6ce57;
      for (var rodada = 0; rodada < 4; rodada++) {
        for (var i = 0; i < str.length; i++) {
          var ch = str.charCodeAt(i);
          h1 = Math.imul(h1 ^ ch, 2654435761);
          h2 = Math.imul(h2 ^ ch, 1597334677);
        }
        h1 = Math.imul(h1 ^ (h1 >>> 16), 2246822507) ^ Math.imul(h2 ^ (h2 >>> 13), 3266489909);
        h2 = Math.imul(h2 ^ (h2 >>> 16), 2246822507) ^ Math.imul(h1 ^ (h1 >>> 13), 3266489909);
        str = (h2 >>> 0).toString(16) + (h1 >>> 0).toString(16) + str;
      }
      return (h2 >>> 0).toString(16).padStart(8, '0') + (h1 >>> 0).toString(16).padStart(8, '0');
    }
    function criarSala(nomeJogador, senha, nomeSala, desafioPara) {"""
B1="""        senha: senha || '',"""
B2="""        senha: '',
        senhaHash: senha ? hashSenhaSala(senha, salald) : '',"""
C1="""        if (data.senha && data.senha !== '' && !isCriador) {
          if (senhaFornecida !== data.senha) {"""
C2="""        if (((data.senhaHash && data.senhaHash !== '') || (data.senha && data.senha !== '')) && !isCriador) {
          var _senhaOk = data.senhaHash ? hashSenhaSala(senhaFornecida || '', salald) === data.senhaHash : senhaFornecida === data.senha;
          if (!_senhaOk) {"""
D1="""        if (data.senha && data.senha !== '') {
          var senhaDigitada = prompt('Digite a senha da sala:');"""
D2="""        if ((data.senhaHash && data.senhaHash !== '') || (data.senha && data.senha !== '')) {
          var senhaDigitada = prompt('Digite a senha da sala:');"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function hashSenhaSala' in js:
    print('PATCH-159 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2)]
ck=[(n,js.count(a)) for n,a,b in pares]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares:js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-159 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
