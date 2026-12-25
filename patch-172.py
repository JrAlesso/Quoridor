# PATCH-172: Sem cards genericos
# Todos os alert/prompt do navegador viram card do jogo.
# Exige o patch-171.
import sys,shutil,subprocess,datetime,os,re
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    window.confirmarAcaoJogo=function(titulo,texto,botao,cb){"""
A2="""    window.avisoJogo=function(texto){if(typeof window.confirmarAcaoJogo==='function'){window.confirmarAcaoJogo('Aviso',String(texto),'OK',function(){});var c=document.getElementById('amigos-confirmar-cancelar');if(c)c.style.display='none';var b=document.getElementById('amigos-confirmar-remover');if(b)b.onclick=function(){document.getElementById('amigos-confirmar-overlay').classList.remove('show');if(c)c.style.display='';};}else alert(texto);};
    window.pedirSenhaSala=function(cb){var ov=document.getElementById('amigos-confirmar-overlay');if(!ov){cb(prompt('Digite a senha da sala:'));return;}ov.querySelector('h2').textContent='Sala privada';var tx=document.getElementById('amigos-confirmar-texto');tx.innerHTML='Digite a senha da sala:<br><input id="senha-sala-input" type="password" style="width:100%;margin-top:10px;padding:10px;border-radius:8px;border:1px solid rgba(212,163,115,0.5);background:rgba(0,0,0,0.35);color:#f0e6d3;font-size:16px;box-sizing:border-box">';var br=document.getElementById('amigos-confirmar-remover');br.textContent='Entrar';var bc=document.getElementById('amigos-confirmar-cancelar');bc.style.display='';ov.classList.add('show');setTimeout(function(){var i=document.getElementById('senha-sala-input');if(i)i.focus();},50);bc.onclick=function(){ov.classList.remove('show');cb(null);};br.onclick=function(){var i=document.getElementById('senha-sala-input');var v=i?i.value:'';ov.classList.remove('show');cb(v);};};
    window.confirmarAcaoJogo=function(titulo,texto,botao,cb){"""
B1="""          var senhaDigitada = prompt('Digite a senha da sala:');
          if (senhaDigitada === null) return;
          entrarSala(salald, nomeJogador, false, senhaDigitada);"""
B2="""          window.pedirSenhaSala(function(senhaDigitada) {
            if (senhaDigitada === null) return;
            entrarSala(salald, nomeJogador, false, senhaDigitada);
          });"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'window.avisoJogo=function' in js:
    print('PATCH-172 ja aplicado. Nada foi alterado.');sys.exit(0)
print('A:',js.count(A1),'B:',js.count(B1))
if js.count(A1)!=1 or js.count(B1)!=1:
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2)
js=js.replace("alert(m.nome + ': ' + m.desc)","window.avisoJogo(m.nome + ': ' + m.desc)")
# alert -> avisoJogo, menos o fallback dentro do avisoJogo
partes=js.split('else alert(texto);};',1)
antes=len(re.findall(r'(?<![\w.])alert\(',partes[1]))
partes[1]=re.sub(r'(?<![\w.])alert\(','window.avisoJogo(',partes[1])
js='else alert(texto);};'.join(partes)
print('Avisos trocados:',antes)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-172 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
