from lib import *
import datetime
def run(pw):
    # E01 XSS em nomes por todos os pontos novos
    DB=base();DB['users/u2']['nome']="<img src=x onerror=alert('xss')>'\"Davi";DB['users/u2']['foto']=FOTO
    def e01(c):
        c.openP();c.row('Davi').locator("button:has-text('Espera')").click();c.w()
        c.pg.fill('#l_max','2');c.pg.click("button:has-text('Salvar vagas')");c.w()
        c.pg.click("button:has-text('← Peladas')");c.pg.click('#mb');c.pg.click("nav button:has-text('Jogadores')");c.w()
        c.pg.locator('.card.pl',has_text='Davi').locator("button:has-text('Editar')").click();c.w();c.pg.click('#phrm_e');c.w()
        bad=c.pg.query_selector_all('img[src="x"]');x=[d for d in c.dialogs if d=='xss']
        return not bad and not x,f'<img> injetada: {len(bad)}; alert executado: {len(x)}; diálogos={[d[:50] for d in c.dialogs]}'
    T('EXP-01','Nome com HTML/aspas nas linhas, confirmações e botão Remover foto',e01,pw,DB=DB)
    # E02 jogador punido tenta se recolocar
    DB=base();rs(DB,'u0','dentro',1,esp=True)
    def e02(c):
        c.openP();c.pg.click("button:has-text('Estou fora')");c.w();c.pg.click("button:has-text('Estou dentro')");c.w()
        r=c.db('peladas/p1/rsvps/u0');st=c.pg.text_content('.big')
        return r.get('espera') is True,f'rsvp={r}; status mostrado="{st}"'
    T('EXP-02','Jogador punido não tira a própria punição (regressão)',e02,pw,DB=DB,uid='u0')
    # E03 remover foto e cancelar não grava; reabrir mostra a foto
    def e03(c):
        c.pg.click('#mb');c.pg.click("nav button:has-text('Jogadores')");c.w()
        c.pg.locator('.card.pl',has_text='Bruno').locator("button:has-text('Editar')").click();c.w();c.pg.click('#phrm_e');c.pg.click("button:has-text('Cancelar')");c.w()
        c.pg.locator('.card.pl',has_text='Bruno').locator("button:has-text('Editar')").click();c.w()
        return 'foto' in c.db('users/u0') and c.pg.is_visible('#phrm_e') and c.pg.query_selector('#ph_e img') is not None,'foto mantida no banco e de volta na tela'
    T('EXP-03','Remover foto e Cancelar não grava nada',e03,pw)
    # E04 remover e escolher outra
    def e04(c):
        c.pg.click('#mb');c.pg.click("nav button:has-text('Jogadores')");c.w()
        c.pg.locator('.card.pl',has_text='Bruno').locator("button:has-text('Editar')").click();c.w();c.pg.click('#phrm_e')
        c.pg.set_input_files('.i input[type=file]',imagem_grande());c.w(800);c.pg.click("button:has-text('Salvar')");c.w()
        f=c.db('users/u0').get('foto','');return f and f!=FOTO,f'nova foto gravada: {bool(f and f!=FOTO)}'
    T('EXP-04','Remover e depois escolher outra foto grava a nova',e04,pw)
    # E05 tela Criar conta (deslogado)
    def e05(c):
        c.pg.click("text=Criar conta");c.w()
        t=c.pg.get_attribute('#s_i','type');c.pg.set_input_files('.i input[type=file]',imagem_grande());c.w(800)
        vis=c.pg.is_visible('#phrm_s');c.pg.click('#phrm_s');c.w(100)
        return t=='date' and vis and c.pg.query_selector('#ph_s img') is None,f'nascimento type={t}; Remover aparece após escolher: {vis}; some ao remover'
    T('EXP-05','Criar conta: calendário e foto escolhida/removida',e05,pw,uid=None)
    # E06 tela estreita 320px
    def e06(c):
        c.openP();sw=c.pg.evaluate('document.documentElement.scrollWidth');c.pg.screenshot(path=OUT+'/q_320.png',full_page=True)
        over=c.pg.evaluate("[...document.querySelectorAll('.sec .pl')].filter(r=>r.scrollWidth>r.clientWidth+1).length")
        return sw<=320 and over==0,f'largura página={sw}; linhas com conteúdo vazando={over}'
    T('EXP-06','Tela de 320 px: lista sem rolagem horizontal',e06,pw,w=320)
    # E07 regressão sorteio
    def e07(c):
        c.openP();c.pg.click("button:has-text('Sortear times')");c.w();c.pg.click('#ok');c.w(400)
        a=c.db('peladas/p1')['status'];t1='Time 1' in c.pg.text_content('main')
        c.pg.click("button:has-text('Cancelar sorteio')");c.w(400)
        return a=='sorteada' and t1 and len(c.secs())==4 and c.pg.query_selector('#l_max') is not None,f'sorteada={a}, times mostrados={t1}; reaberta: seções={len(c.secs())}, campo vagas volta'
    T('EXP-07','Sortear e cancelar sorteio (regressão)',e07,pw)
    # E08 busca se mantém após mudar alguém
    def e08(c):
        c.openP();c.pg.fill('input.fq','gil');c.w(100);c.row('Gil').locator("button:has-text('Dentro')").click();c.w()
        q=c.pg.input_value('input.fq');vis=c.pg.eval_on_selector_all('.sec .pl','e=>e.filter(x=>x.style.display!=="none").length')
        return q=='gil' and vis==1,f'busca após o clique="{q}", linhas visíveis={vis}'
    T('EXP-08','Busca não se perde ao mudar presença',e08,pw)
    # E09 pendentes e inativos fora da lista
    T('EXP-09','Pendente não aparece na lista',lambda c:(c.openP(),('Pendente' not in c.pg.text_content('main'),'ok'))[1],pw)
    # E10 atualização de outro admin enquanto digita vagas
    def e10(c):
        c.openP();c.pg.click('#l_max');c.pg.keyboard.type('0')
        c.pg.evaluate("import('https://www.gstatic.com/firebasejs/10.12.2/firebase-firestore.js').then(F=>F.setDoc(F.doc({},'peladas','p1','rsvps','u6'),{intent:'dentro',ts:Date.now(),by:'u6'}))");c.w(400)
        v=c.pg.input_value('#l_max')
        return v=='40',f'valor digitado preservado durante atualização ao vivo: "{v}"'
    T('EXP-10','Atualização ao vivo não apaga o que o admin digita',e10,pw)
    # E11 hora no passado hoje
    def e11(c):
        c.pg.click("button:has-text('+ Nova pelada')");c.w()
        c.pg.fill('#n_d',datetime.date.today().isoformat());c.pg.fill('#n_h','00:01');c.pg.click("button:has-text('Criar pelada')");c.w()
        add=[x for x in c.pg.evaluate('window.__W') if x[0]=='add']
        return not add,f'pelada hoje 00:01 (já passou) criada: {bool(add)}'
    T('EXP-11','Data de hoje com hora que já passou',e11,pw)
    # E12 destaque do botão para quem está na espera por falta de vaga
    def e12(c):
        c.openP();r=c.row('Fabio');cls=r.locator("button:has-text('Espera')").get_attribute('class');tag=r.inner_text()
        return True,f'Fabio (espera por falta de vaga, sem punição): botão Espera com classe "{cls}"; etiqueta punição: {"punição" in tag}'
    T('EXP-12','Destaque de quem está na espera sem punição (observação)',e12,pw)
    # E13 salvar vagas sem mudar
    def e13(c):
        c.openP();n=len(c.dialogs);c.pg.click("button:has-text('Salvar vagas')");c.w()
        return True,f'salvar com o mesmo valor: {len(c.dialogs)-n} aviso(s)'
    T('EXP-13','Salvar vagas com o mesmo valor (observação)',e13,pw)
    # E14 modo escuro lista
    def e14(c):
        c.openP();c.pg.screenshot(path=OUT+'/q_dark.png',full_page=True);return True,'captura em modo escuro'
    T('EXP-14','Modo escuro da lista',e14,pw,dark=True)
    # E15 usuário antigo só com idade
    DB=base();DB['users/u3'].pop('nascimento');DB['users/u3']['idade']=30
    def e15(c):
        c.pg.click('#mb');c.pg.click("nav button:has-text('Jogadores')");c.w()
        c.pg.locator('.card.pl',has_text='Edu').locator("button:has-text('Editar')").click();c.w();c.pg.click("button:has-text('Salvar')");c.w()
        return True,f'cadastro antigo sem data: ao salvar → "{c.last()}"'
    T('EXP-15','Cadastro antigo só com idade (observação)',e15,pw,DB=DB)
    # E16 admin pune a si mesmo e se tira
    DB=base();rs(DB,'a1','dentro',0)
    def e16(c):
        c.openP();c.row('Ana Admin').locator("button:has-text('Espera')").click();c.w();a=c.db('peladas/p1/rsvps/a1')
        c.row('Ana Admin').locator("button:has-text('Dentro')").click();c.w();b=c.db('peladas/p1/rsvps/a1')
        return a.get('espera') and not b.get('espera') and 'Ana Admin' in c.sec('Dentro'),f'punida={a.get("espera")}; depois de Dentro volta à vaga original: {"Ana Admin" in c.sec("Dentro")}'
    T('EXP-16','Admin se pune e se tira (posição original)',e16,pw,DB=DB)
