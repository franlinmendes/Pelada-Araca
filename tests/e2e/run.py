"""Executa todos os testes de tela e gera o relatório.

Uso:  python tests/e2e/run.py            (todos)
      python tests/e2e/run.py grupos     (só os arquivos cujo nome contém "grupos")
Sai com código 1 se algum teste falhar (é o que faz a pipeline ficar vermelha)."""
import importlib,os,sys,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib
from playwright.sync_api import sync_playwright
ARQUIVOS=[('t_entrega_a','Entrega A: calendário, lista única, copiar, vagas, foto'),
          ('t_exploratorio','Exploratório: bordas, telas estreitas, regressão'),
          ('t_grupos','Grupos e convites'),
          ('t_seguranca','Segurança e perda de dados'),
          ('t_migracao','Migração para grupos'),
          ('t_roteiro','Roteiro do TESTES.md')]
filtro=sys.argv[1] if len(sys.argv)>1 else ''
todos=[];t0=time.time()
with sync_playwright() as pw:
    for mod,titulo in ARQUIVOS:
        if filtro and filtro not in mod:continue
        if not os.path.exists(os.path.join(os.path.dirname(__file__),mod+'.py')):continue
        print(f'\n=== {titulo} ===',flush=True)
        lib.RES.clear()
        try:importlib.import_module(mod).run(pw)
        except Exception as e:lib.RES.append((mod,'FALHOU','arquivo inteiro',f'EXCEÇÃO: {e}'))
        lib.fechar_navegador()
        todos+= [(titulo,)+r for r in lib.RES]
cont={k:sum(1 for r in todos if r[2]==k) for k in ('PASSOU','FALHOU','MANUAL','REGRAS')}
linhas=[f'# Testes de tela\n',f"**{cont['PASSOU']} passaram, {cont['FALHOU']} falharam.** {cont['REGRAS']} são cobertos pelo job de regras (emulador) e {cont['MANUAL']} precisam de teste manual ({time.time()-t0:.0f} s)\n"]
if cont['FALHOU']:
    linhas.append('\n## Falhas\n\n| Caso | Descrição | Detalhe |\n|---|---|---|')
    linhas+= [f'| {r[1]} | {r[3]} | {str(r[4]).replace("|","/")[:300]} |' for r in todos if r[2]=='FALHOU']
grupo=None
for r in todos:
    if r[0]!=grupo:
        grupo=r[0];linhas.append(f'\n## {grupo}\n\n| Caso | Resultado | Descrição | Detalhe |\n|---|---|---|---|')
    linhas.append(f'| {r[1]} | {r[2]} | {r[3]} | {str(r[4]).replace("|","/")[:200]} |')
rel='\n'.join(linhas)+'\n'
open(os.path.join(lib.OUT,'relatorio.md'),'w').write(rel)
if os.environ.get('GITHUB_STEP_SUMMARY'):open(os.environ['GITHUB_STEP_SUMMARY'],'a').write(rel)
print(f"\nResumo: {cont['PASSOU']} passaram, {cont['FALHOU']} falharam, {cont['REGRAS']} no job de regras, {cont['MANUAL']} manuais. Relatório: tests/e2e/saida/relatorio.md")
sys.exit(1 if cont['FALHOU'] else 0)
