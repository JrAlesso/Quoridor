# PATCH-161: Emotes em fila
# Dois emotes rapidos: o segundo espera o primeiro sair
# da tela. Exige o patch-160.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      toast.textContent = emote.emoji + ' ' + emote.de + ': ' + emote.texto;
      toast.style.display = 'block';
      if (window._emoteToastTimer) clearTimeout(window._emoteToastTimer);
      window._emoteToastTimer = setTimeout(function() { toast.style.display = 'none'; }, 2500);"""
A2="""      window._filaEmotes = window._filaEmotes || [];
      if (toast.style.display === 'block') { if (window._filaEmotes.length < 5) window._filaEmotes.push(emote); return; }
      toast.textContent = emote.emoji + ' ' + emote.de + ': ' + emote.texto;
      toast.style.display = 'block';
      if (window._emoteToastTimer) clearTimeout(window._emoteToastTimer);
      window._emoteToastTimer = setTimeout(function() {
        toast.style.display = 'none';
        var _prox = (window._filaEmotes || []).shift();
        if (_prox) { _ultimoEmoteRecebido = 0; _prox.ts = Date.now(); mostrarEmote(_prox); }
      }, 2500);"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '_filaEmotes' in js:
    print('PATCH-161 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-161 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
