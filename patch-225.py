# PATCH-225: Conquista junto dos trofeus
# Linha separada nos dois perfis; equipar troca o titulo.
# Exige o patch-224.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""{label:'🏆 Troféus da Arena',trofeus:o}"""
A2="""{label:'🎖️ Conquista da Arena',value:o.conquistaEquipada||'Nenhuma equipada'},{label:'🏆 Troféus da Arena',trofeus:o}"""
B1="""        item.innerHTML='<span class="stat-label"><span class="info-icon">i</span>🏆 Troféus da Arena</span>"""
B2="""        var cq=document.createElement('div');cq.className='profile-item';
        cq.innerHTML='<span class="stat-label"><span class="info-icon">i</span>🎖️ Conquista da Arena</span><span class="stat-value">'+(stats.conquistaEquipada||'Nenhuma equipada')+'</span><div class="stat-desc">Equipar uma conquista da Arena troca teu título por ela.</div>';
        list.appendChild(cq);
        item.innerHTML='<span class="stat-label"><span class="info-icon">i</span>🏆 Troféus da Arena</span>"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'Equipar uma conquista da Arena troca' in js:
    print('PATCH-225 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2)]
for n,a,b in pares:print(n+':',js.count(a))
if not all(js.count(a)==1 for n,a,b in pares):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares:js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-225 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
