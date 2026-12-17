from lib import *
import datetime
def twoGroups(DB):
    DB['grupos/g2']={'nome':'Pelada de Quinta','criadoPor':'u0','criadoEm':OLD,'vagasPadrao':14,'localPadrao':'Rua X, 100','codigo':'QUINTA22'}
    DB['codigos/QUINTA22']={'gid':'g2','nome':'Pelada de Quinta','ts':OLD}
    DB['grupos/g2/membros/u0']={'uid':'u0','gid':'g2','grupoNome':'Pelada de Quinta','nome':'Bruno','email':'bruno@x.com','pos':'zagueiro','status':'aprovado','admin':True,'mensalista':False}
    DB['grupos/g2/membros/a1']={'uid':'a1','gid':'g2','grupoNome':'Pelada de Quinta','nome':'Ana Admin','email':'adm@x.com','pos':'meia','status':'aprovado','admin':False,'mensalista':True}
    DB['grupos/g2/peladas/q1']={'titulo':'Quinta 18/12','data':'2026-12-18T20:00','max':14,'status':'aberta','createdAt':OLD,'local':''}
    DB['grupos/g2/ratings/a1']={'nota':9,'vel':8}
    DB['grupos/araca/ratings/a1']={'nota':6,'vel':5}
    return DB
def novo(DB,uid='z1',nome='Zeca',email='zeca@x.com'):
    DB[f'users/{uid}']={'nome':nome,'email':email,'pos':'meia','nascimento':'1992-03-03'};return DB
def menu(c,txt):c.pg.click('#mb');c.w(150);c.pg.click(f"nav button:has-text('{txt}')");c.w()
def run(pw):
    def g01(c):
        t=c.pg.text_content('main');nav=c.pg.is_visible('#nav')
        return 'Meus grupos' in t and 'Criar um grupo' in t and 'Entrar com um convite' in t and 'nenhum grupo' in t and not nav,'tela Meus grupos com criar e entrar; sem menu'
    T('GRP-01','Usuário sem grupo vê Meus grupos',g01,pw,DB=novo(base()),uid='z1',email='zeca@x.com')
    def g02(c):
        c.pg.fill('#g_n','Racha do Zeca');c.pg.click("button:has-text('Criar grupo')");c.w(600)
        db=c.pg.evaluate('window.__DB');gid=[k.split('/')[1] for k in db if k.startswith('grupos/') and k.count('/')==1 and db[k].get('nome')=='Racha do Zeca'][0]
        m=db[f'grupos/{gid}/membros/z1'];g=db[f'grupos/{gid}'];cod=g.get('codigo')
        pel=[k for k in db if k.startswith(f'grupos/{gid}/peladas')];reg=[k for k in db if k.startswith(f'grupos/{gid}/regras')]
        hdr=c.pg.text_content('#gname');menu(c,'Convidar');link=c.pg.input_value('#cv_l')
        ok=m['admin'] and m['status']=='aprovado' and cod and db.get(f'codigos/{cod}',{}).get('gid')==gid and not pel and not reg and hdr=='Racha do Zeca' and link.endswith('?g='+cod)
        return ok,f'admin={m["admin"]}, peladas={len(pel)}, regras={len(reg)}, cabeçalho="{hdr}", link={link}'
    T('GRP-02','Criar grupo: único admin, sem peladas/regras, link de convite',g02,pw,DB=novo(base()),uid='z1',email='zeca@x.com')
    def g03(c):
        c.pg.click('#mb');c.w(150);items=c.pg.eval_on_selector_all('nav button','e=>e.map(x=>x.textContent.trim())')
        return not any('Regras' in i for i in items) and any('Convidar' in i for i in items) and any('Trocar de grupo' in i for i in items),f'menu do jogador: {items}'
    DB=base();del DB['grupos/araca/membros/u1'];DB['grupos/x/membros/u1']={'uid':'u1','gid':'x','grupoNome':'Novo','nome':'Caio','status':'aprovado','admin':False,'mensalista':False}
    DB['grupos/x']={'nome':'Novo','criadoPor':'a1','criadoEm':NOW}
    T('GRP-03','Grupo sem regras: jogador não vê Regras',g03,pw,DB=DB,uid='u1',email='caio@x.com')
    def g04(c):
        c.pg.fill('#j_c','http://t/index.html?g=QUINTA22');c.pg.click("button:has-text('Pedir para entrar')");c.w(500)
        m=c.pg.evaluate("window.__DB['grupos/g2/membros/z1']");t=c.pg.text_content('main')
        return m and m['status']=='pendente' and m['codigo']=='QUINTA22' and not m['admin'] and 'Aguardando aprovação' in t,f'pedido={m and m["status"]}; aviso="{c.last()[:60]}"; lista mostra Aguardando aprovação'
    T('GRP-04','Entrar pelo link: fica pendente',g04,pw,DB=novo(twoGroups(base())),uid='z1',email='zeca@x.com')
    def g05(c):
        c.pg.click("button.gl:has-text('Pelada Flor')");c.w(400);menu(c,'Jogadores');c.w()
        c.pg.locator('.pl',has_text='Zeca').locator("button:has-text('Aprovar')").click();c.w()
        return c.pg.evaluate("window.__DB['grupos/araca/membros/z1'].status")=='aprovado','admin aprovou o pedido'
    DB=twoGroups(base());novo(DB);DB['grupos/araca/membros/z1']={'uid':'z1','gid':'araca','grupoNome':'Pelada Flor do Araçá','nome':'Zeca','email':'zeca@x.com','pos':'meia','status':'pendente','admin':False,'mensalista':False,'codigo':'ARACA234'}
    T('GRP-05','Admin aprova pedido de entrada',g05,pw,DB=DB)
    def g06(c):
        t0=c.pg.text_content('main');two='Pelada Flor do Araçá' in t0 and 'Pelada de Quinta' in t0
        c.pg.click("button.gl:has-text('Pelada Flor')");c.w(400);a1=c.pg.text_content('main');adm=c.pg.evaluate('isAdm()')
        menu(c,'Trocar de grupo');c.pg.click("button.gl:has-text('Quinta')");c.w(400);a2=c.pg.text_content('main');adm2=c.pg.evaluate('isAdm()');hdr=c.pg.text_content('#gname')
        c.pg.click('#mb');c.w(150);items=c.pg.eval_on_selector_all('nav button','e=>e.map(x=>x.textContent.trim())')
        ok=two and 'Pelada Teste' in a1 and 'Quinta 18/12' in a2 and 'Pelada Teste' not in a2 and adm and not adm2 and hdr=='Pelada de Quinta' and not any('Jogadores' in i for i in items)
        return ok,f'2 grupos listados={two}; admin no Araçá={adm}, no Quinta={adm2}; peladas trocam; menu Quinta={items}'
    T('GRP-06','Dois grupos: escolhe, troca, papéis por grupo',g06,pw,DB=twoGroups(base()))
    T('GRP-07','Um só grupo: abre direto',lambda c:('Pelada Teste' in c.pg.text_content('main') and c.pg.text_content('#gname')=='Pelada Flor do Araçá','abriu direto no grupo'),pw,DB=base(),uid='u1',email='caio@x.com')
    def g08(c):
        menu(c,'Convidar');c.pg.fill('#iv_e','Zeca@X.com');c.answer=False;c.pg.click("button:has-text('Convidar')");c.w()
        inv=c.pg.evaluate("window.__DB['grupos/araca/convites/zeca@x.com']")
        return inv and inv['email']=='zeca@x.com' and inv['gid']=='araca' and 'Convite criado' in c.last(),f'convite={inv and inv["email"]}; lista mostra: {"zeca@x.com" in c.pg.text_content("main")}'
    T('GRP-08a','Admin convida por e-mail (normaliza minúsculas)',g08,pw,DB=novo(base()))
    def g08b(c):
        t=c.pg.text_content('main');ok1='Convites para você' in t and 'Pelada Flor do Araçá' in t
        c.pg.click("button:has-text('Aceitar')");c.w(500)
        m=c.pg.evaluate("window.__DB['grupos/araca/membros/z1']");inv=c.pg.evaluate("window.__DB['grupos/araca/convites/zeca@x.com']")
        return ok1 and m['status']=='aprovado' and not m['admin'] and inv is None and 'Pelada Teste' in c.pg.text_content('main'),f'convite visto={ok1}; entrou aprovado={m["status"]}; convite apagado={inv is None}; abriu o grupo'
    DB=novo(base());DB['grupos/araca/convites/zeca@x.com']={'email':'zeca@x.com','gid':'araca','grupoNome':'Pelada Flor do Araçá','por':'Ana Admin','ts':NOW}
    T('GRP-08b','Convidado aceita e entra direto',g08b,pw,DB=DB,uid='z1',email='Zeca@x.com')
    def g09(c):
        c.pg.click("button:has-text('Recusar')");c.w()
        return c.pg.evaluate("window.__DB['grupos/araca/convites/zeca@x.com']") is None and 'grupos/araca/membros/z1' not in c.pg.evaluate('window.__DB'),'convite apagado, sem vínculo'
    T('GRP-09','Recusar convite',g09,pw,DB=DB,uid='z1',email='zeca@x.com')
    def g10(c):
        c.pg.fill('#j_c','XXXX9999');c.pg.click("button:has-text('Pedir para entrar')");c.w()
        return 'não vale mais' in c.last(),f'aviso="{c.last()}"'
    T('GRP-10','Código inválido',g10,pw,DB=novo(base()),uid='z1',email='zeca@x.com')
    def g11(c):
        c.w(600);m=c.pg.evaluate("window.__DB['grupos/g2/membros/z1']")
        return m and m['status']=='pendente' and 'Pedido enviado' in c.last(),f'pedido criado ao abrir o link: {m and m["status"]}; aviso="{c.last()[:50]}"'
    T('GRP-11','Link ?g= aberto: pedido criado depois do login',g11,pw,DB=novo(twoGroups(base())),uid='z1',email='zeca@x.com',url='http://t/index.html?g=QUINTA22')
    def g11b(c):
        t=c.pg.text_content('main');st=c.pg.evaluate("localStorage.getItem('pr-convite')")
        return 'Você recebeu um convite' in t and st=='QUINTA22','tela de login avisa do convite e guarda o código'
    T('GRP-11b','Link aberto deslogado: aviso no login',g11b,pw,DB=twoGroups(base()),uid=None,url='http://t/index.html?g=QUINTA22')
    def g12(c):
        menu(c,'Jogadores');c.pg.locator('.card.pl',has_text='Davi').locator("button:has-text('Editar')").click();c.w()
        c.pg.click("button:has-text('Remover do grupo')");c.w(500);db=c.pg.evaluate('window.__DB')
        ok='grupos/araca/membros/u2' not in db and 'grupos/araca/peladas/p1/rsvps/u2' not in db and 'users/u2' in db and 'grupos/araca/ratings/u2' not in db
        return ok and 'continua cadastrado' in c.dialogs[-1],f'vínculo apagado, presença liberada, notas do grupo apagadas, cadastro no app mantido; aviso: "{c.dialogs[-1][:70]}"'
    DB=base();DB['grupos/araca/ratings/u2']={'nota':7,'vel':6}
    T('GRP-12','Remover do grupo mantém o cadastro no app',g12,pw,DB=DB)
    def g13(c):
        menu(c,'Perfil');c.pg.click("button:has-text('Sair do grupo')");c.w(500);db=c.pg.evaluate('window.__DB')
        return 'grupos/araca/membros/u1' not in db and db['grupos/araca/peladas/p1/rsvps/u1']['intent']=='fora' and 'Meus grupos' in c.pg.text_content('main'),'saiu, presença virou fora (vaga liberada), voltou para Meus grupos'
    T('GRP-13','Jogador sai do grupo',g13,pw,DB=base(),uid='u1',email='caio@x.com')
    def g13b(c):
        menu(c,'Perfil');return c.pg.locator("button:has-text('Sair do grupo')").count()==0,'admin não vê Sair do grupo'
    T('GRP-13b','Admin não pode sair do grupo',g13b,pw,DB=base())
    def g14(c):
        c.pg.click("button.gl:has-text('Pelada Flor')");c.w(300);menu(c,'Perfil');c.pg.fill('#p_n','Ana Maria');c.pg.click("button:has-text('Salvar')");c.w(400)
        db=c.pg.evaluate('window.__DB')
        return db['users/a1']['nome']=='Ana Maria' and db['grupos/araca/membros/a1']['nome']=='Ana Maria' and db['grupos/g2/membros/a1']['nome']=='Ana Maria','nome atualizado no cadastro e nos 2 grupos'
    T('GRP-14','Perfil vale para todos os grupos',g14,pw,DB=twoGroups(base()))
    def g15(c):
        menu(c,'Grupo e avisos');c.pg.fill('#gc_n','Araçá Raiz');c.pg.fill('#gc_v','18');c.pg.click("button:has-text('Salvar dados do grupo')");c.w(500)
        db=c.pg.evaluate('window.__DB')
        ok=db['grupos/araca']['nome']=='Araçá Raiz' and db['grupos/araca']['vagasPadrao']==18 and db['grupos/araca/membros/u3']['grupoNome']=='Araçá Raiz' and db['codigos/ARACA234']['nome']=='Araçá Raiz'
        c.pg.fill('#gc_n','A');c.pg.click("button:has-text('Salvar dados do grupo')");c.w();a=c.last()
        return ok and 'nome do grupo' in a,f'renomeado em grupo, vínculos e código; nome de 1 letra: "{a}"'
    T('GRP-15','Admin muda nome, vagas e local padrão',g15,pw)
    def g16(c):
        c.pg.click("button:has-text('+ Nova pelada')");c.w()
        v=(c.pg.input_value('#n_t'),c.pg.input_value('#n_m'),c.pg.input_value('#n_l'))
        return v==('Pelada Flor do Araçá','20','https://maps.app.goo.gl/GMAQRhsgS6eGXB4j8'),f'padrões={v}'
    T('GRP-16','Nova pelada usa os padrões do grupo',g16,pw)
    # Notas ajustáveis
    DB=base();DB['grupos/araca/peladas/p1'].update(status='finalizada',votacaoAte=NOW-1000,participantes=['a1','u0','u1','u2'])
    DB['grupos/araca/ratings/u0']={'nota':6,'vel':5}
    for v in ['a1','u1','u2']:DB[f'grupos/araca/peladas/p1/votos/{v}']={'notas':{'u0':8},'ts':NOW}
    def g17(c):
        c.openP();row=c.pg.locator('.pl',has_text='Bruno').filter(has=c.pg.locator('select'))
        sel=row.locator('select');v0=sel.input_value();sel.select_option('7');row.locator("button:has-text('Aceitar')").click();c.w(400)
        db=c.pg.evaluate('window.__DB');r=db['grupos/araca/ratings/u0'];d=db['grupos/araca/peladas/p1/decisoes/u0']
        txt=c.pg.text_content('main')
        return v0=='8' and r['nota']==7 and d['para']==7 and d['sugerida']==8 and d['de']==6 and 'sugerida 8' in txt,f'sugestão vinha {v0}; aplicada {r["nota"]}; registro de={d["de"]} para={d["para"]} sugerida={d["sugerida"]}'
    T('GRP-17','Admin ajusta a nota antes de aceitar (sugerida 8 → aplica 7)',g17,pw,DB=DB)
    def g18(c):
        c.pg.click("button.gl:has-text('Pelada Flor')") if c.pg.locator("button.gl").count() else None
        t=c.pg.text_content('main');return 'Aguardando aprovação' in t and 'Pelada Teste' not in t,'pendente não vê peladas'
    T('GRP-18','Pendente não entra no grupo',g18,pw,DB=base(),uid='pend',email='p@x.com')
    def g19(c):
        menu(c,'Jogadores');c.pg.click("button:has-text('+ Cadastrar jogador')");c.w()
        c.pg.fill('#e_n','Novo Jogador');c.pg.fill('#e_e','Novo@x.com');c.pg.fill('#e_i','1990-01-01');c.pg.click("button:has-text('Salvar')");c.w(600)
        db=c.pg.evaluate('window.__DB');m=[(k,v) for k,v in db.items() if k.startswith('grupos/araca/membros/') and v.get('email')=='novo@x.com'];u=[k for k,v in db.items() if k.startswith('users/') and v.get('email')=='novo@x.com']
        return m and m[0][1]['status']=='aprovado' and m[0][1]['email']=='novo@x.com' and u,f'vínculo aprovado={bool(m)}; cadastro no app criado={bool(u)}'
    T('GRP-19','Admin cadastra jogador direto no grupo',g19,pw)
    def g20(c):
        menu(c,'Convidar');t=c.pg.text_content('main');ok=c.pg.input_value('#cv_l').endswith('?g=ARACA234') and 'Convidar por e-mail' not in t
        c.pg.click("button:has-text('Copiar convite')");c.w();clip=c.pg.evaluate('window.__CLIP')
        return ok and 'ARACA234' in clip,f'jogador vê o link e copia; sem convite por e-mail; texto: {clip.splitlines()[0]}'
    T('GRP-20','Jogador compartilha o link (sem convite por e-mail)',g20,pw,DB=base(),uid='u1',email='caio@x.com')
    def g21(c):
        menu(c,'Convidar');c.pg.click("button:has-text('Gerar novo link')");c.w(500);db=c.pg.evaluate('window.__DB');novo=db['grupos/araca']['codigo']
        return novo!='ARACA234' and 'codigos/ARACA234' not in db and db['codigos/'+novo]['gid']=='araca',f'novo código {novo}; antigo apagado'
    T('GRP-21','Gerar novo link invalida o antigo',g21,pw)
    def g22(c):
        c.pg.set_viewport_size({'width':320,'height':700});c.w(300);sw=c.pg.evaluate('document.documentElement.scrollWidth');c.pg.screenshot(path=OUT+'/q_grupos.png',full_page=True)
        return sw<=320,f'tela Meus grupos em 320 px: largura {sw}'
    DB=novo(twoGroups(base()),uid='a1',nome='Ana Admin',email='adm@x.com');DB['grupos/zz/convites/adm@x.com']={'email':'adm@x.com','gid':'zz','grupoNome':'Fut de Sábado com um nome bem comprido','por':'Fulano','ts':NOW}
    T('GRP-22','Tela Meus grupos em 320 px, com convite',g22,pw,DB=DB,email='adm@x.com')
    def g23(c):
        t=c.pg.text_content('main');return 'Meus grupos' in t and 'Convites para você' in t,'1 grupo + convite pendente: mostra a tela de grupos'
    T('GRP-23','Um grupo mas com convite pendente: tela de grupos',g23,pw,DB=DB.__class__({k:v for k,v in DB.items() if not k.startswith('grupos/g2')}) if False else (lambda d:(d.pop('grupos/g2/membros/a1'),d)[1])(dict(DB)),email='adm@x.com')
    def g24(c):
        t=c.pg.text_content('header');ttl=c.pg.title();img=c.pg.get_attribute('header img','src')
        return 'Pelada Raiz' in t and ttl=='Pelada Raiz' and img=='logo-192.png',f'cabeçalho="{t.strip()[:60]}", título="{ttl}"'
    T('GRP-24','Marca Pelada Raiz no cabeçalho e no título',g24,pw)
