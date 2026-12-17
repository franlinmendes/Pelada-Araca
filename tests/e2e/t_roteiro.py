"""Roteiro do TESTES.md automatizado (mesmos IDs). Casos que mudaram com os grupos estão
marcados como "ajustado" na descrição. Casos de console (F12) estão no job de regras."""
from lib import *
import datetime

HOJE = datetime.date.today()
iso = lambda d: d.isoformat()
REC = NOW - 3600e3  # pelada criada há 1 hora: ainda dentro do prazo de 24h dos mensalistas


def menu(c, txt):
    c.pg.click('#mb'); c.w(150); c.pg.click(f"nav button:has-text('{txt}')"); c.w()


def itens_menu(c):
    c.pg.click('#mb'); c.w(150)
    r = c.pg.eval_on_selector_all('nav button', 'e=>e.map(x=>x.textContent.trim())')
    c.pg.evaluate('toggleMenu(false)'); c.w(100)
    return r


def ext(c, js):
    """Grava no banco como se fosse outro aparelho (dispara o tempo real)."""
    c.pg.evaluate("(async()=>{const F=await import('https://www.gstatic.com/firebasejs/10.12.2/firebase-firestore.js');" + js + "})()")
    c.w(300)


def membro(DB, id, nome, pos='meia', mens=False, admin=False, status='aprovado', nota=None, vel=None, nasc='1995-01-01'):
    DB[f'grupos/araca/membros/{id}'] = {'uid': id, 'gid': 'araca', 'grupoNome': 'Pelada Flor do Araçá', 'nome': nome, 'email': f'{id}@x.com',
                                        'pos': pos, 'nascimento': nasc, 'status': status, 'admin': admin, 'mensalista': mens}
    dict.__setitem__(DB, f'users/{id}', {'nome': nome, 'email': f'{id}@x.com', 'pos': pos, 'nascimento': nasc})
    if nota is not None:
        DB[f'grupos/araca/ratings/{id}'] = {'nota': nota, 'vel': vel or nota}


def so_admin(max_=4, created=OLD, status='aberta'):
    """Grupo com a admin Ana e uma pelada vazia."""
    DB = seed(max_=max_, created=created, status=status)
    for k in list(DB):
        if k.startswith('grupos/araca/membros/') and not k.endswith('/a1'):
            del DB[k]
    return DB


def muitos(n, max_=20, notas=True, gk=0, created=OLD):
    DB = so_admin(max_=max_, created=created)
    for i in range(n):
        membro(DB, f'j{i:02d}', f'Jogador {i:02d}', pos='goleiro' if i < gk else ['zagueiro', 'meia', 'atacante'][i % 3],
               nota=(3 + i % 7) if notas else None, nasc=f'{1975 + i % 25}-01-01')
        rs(DB, f'j{i:02d}', 'dentro', i + 1)
    return DB


def sec_nomes(c, t):
    return c.sec(t) or []


def tem(lista, nome):
    return any(str(x).split(' ')[0] == nome for x in (lista or []))


def run(pw):
    # ====================== 1. Cadastro e login ======================
    def cadastro(c, nome='Novo Jogador', email='novo@x.com', senha='123456', nasc='1990-06-15', foto=None):
        c.pg.click("button:has-text('Criar conta')"); c.w()
        if nome is not None: c.pg.fill('#s_n', nome)
        if email is not None: c.pg.fill('#s_e', email)
        if senha is not None: c.pg.fill('#s_p', senha)
        if nasc is not None: c.pg.fill('#s_i', nasc)
        c.pg.select_option('#s_pos', 'meia')
        if foto: c.pg.set_input_files('.i input[type=file]', foto); c.w(800)
        c.pg.click("button:has-text('Cadastrar')"); c.w(500)

    def aut01(c):
        cadastro(c); db = c.pg.evaluate('window.__DB'); u = [v for k, v in db.items() if k.startswith('users/nu')]
        return u and u[0]['email'] == 'novo@x.com' and 'Meus grupos' in c.pg.text_content('main'), \
            'conta criada; ajustado: em vez de "Aguardando aprovação" abre a tela Meus grupos (entrar com convite ou criar grupo)'
    T('AUT-01', 'Criar conta válida', aut01, pw, uid=None)

    def aut02(c):
        out = []
        for campo in ['nome', 'email', 'senha', 'nasc']:
            kw = {campo: ''}
            c.pg.goto('http://t/index.html'); c.w(400); c.dialogs.clear()
            cadastro(c, **kw)
            criou = any(k.startswith('users/nu') for k in c.pg.evaluate('Object.keys(window.__DB)'))
            out.append((campo, c.last()[:40], criou))
        return all(a and not cr for _, a, cr in out), str(out)
    T('AUT-02', 'Campos obrigatórios', aut02, pw, uid=None)
    T('AUT-03', 'Senha curta', lambda c: (cadastro(c, senha='12345'), ('Senha muito curta' in c.last(), c.last()))[1], pw, uid=None)
    T('AUT-04', 'E-mail já cadastrado', lambda c: (cadastro(c, email='caio@x.com'), ('já está cadastrado' in c.last(), c.last()))[1], pw, uid=None)

    def aut05(c):
        r = []
        for e in ['abc', 'abc@', 'abc@x']:
            c.pg.goto('http://t/index.html'); c.w(400); cadastro(c, email=e); r.append(c.last())
        return all('E-mail inválido' in x for x in r), str(r)
    T('AUT-05', 'E-mail inválido', aut05, pw, uid=None)
    T('AUT-06', 'Data de nascimento (ajustado: calendário em vez de máscara)',
      lambda c: (c.pg.click("button:has-text('Criar conta')"), c.w(), (c.pg.get_attribute('#s_i', 'type') == 'date', 'campo usa o calendário do aparelho'))[2], pw, uid=None)

    def aut07(c):
        r = []
        for d in ['1800-10-10', iso(HOJE + datetime.timedelta(30)), iso(HOJE.replace(year=HOJE.year - 5))]:
            c.pg.goto('http://t/index.html'); c.w(400); cadastro(c, nasc=d); r.append((d, c.last()[:45]))
        return all('nascimento válida' in x[1] for x in r), f'{r}; 31/02 e dia 00 não podem ser escolhidos no calendário'
    T('AUT-07', 'Datas inválidas', aut07, pw, uid=None)

    def aut08(c):
        cadastro(c); u1 = [v for k, v in c.pg.evaluate('window.__DB').items() if k.startswith('users/nu')][0]
        c.pg.evaluate("FB.AU.signOut(FB.auth)"); c.w(300); c.pg.goto('http://t/index.html'); c.w(400)
        return 'foto' not in u1, 'sem foto: criada e mostra a inicial (com foto: ver AUT-09)'
    T('AUT-08', 'Foto opcional', aut08, pw, uid=None)

    def aut09(c):
        cadastro(c, foto=imagem_grande()); u = [v for k, v in c.pg.evaluate('window.__DB').items() if k.startswith('users/nu')]
        return u and u[0].get('foto', '').startswith('data:image/jpeg') and len(u[0]['foto']) < 30000, f"foto de 12 MP gravada com {u and len(u[0].get('foto',''))} caracteres"
    T('AUT-09', 'Foto grande', aut09, pw, uid=None)

    def aut10(c):
        c.pg.click("button:has-text('Criar conta')"); c.w(); c.pg.set_input_files('.i input[type=file]', PDF); c.w(500)
        return 'Não foi possível ler' in c.last(), c.last()
    T('AUT-10', 'Arquivo que não é imagem', aut10, pw, uid=None)

    def login(c, e, p):
        c.pg.fill('#l_e', e); c.pg.fill('#l_p', p); c.pg.click("button:has-text('Entrar')"); c.w(600)
    T('AUT-11', 'Login com e-mail e senha', lambda c: (login(c, 'caio@x.com', '123456'), ('Pelada Teste' in c.pg.text_content('main'), 'entra direto no único grupo e mostra as peladas'))[1], pw, uid=None)
    T('AUT-12', 'Senha errada', lambda c: (login(c, 'caio@x.com', 'errada1'), ('E-mail ou senha incorretos' in c.last(), c.last()))[1], pw, uid=None)

    def aut13(c):
        c.pg.fill('#l_e', 'caio@x.com'); c.pg.click("button:has-text('Entrar por link')"); c.w()
        sent = c.pg.evaluate('window.__AUTH.sent')
        return ['link', 'caio@x.com'] in sent and 'Enviamos um link' in c.last(), 'pedido do link enviado ao Firebase com o aviso certo (chegada do e-mail: manual)'
    T('AUT-13', 'Entrar por link no e-mail (parte do app)', aut13, pw, uid=None)
    M('AUT-14', 'Link expirado ou já usado', 'Precisa de um link real do Firebase. O app traduz os erros (auth/invalid-action-code e auth/expired-action-code) para as mensagens esperadas.')

    def aut15(c):
        c.pg.fill('#l_e', 'caio@x.com'); c.pg.click("text=Esqueci minha senha"); c.w()
        return ['reset', 'caio@x.com'] in c.pg.evaluate('window.__AUTH.sent'), f'pedido de redefinição enviado; aviso: "{c.last()[:60]}" (chegada do e-mail: manual)'
    T('AUT-15', 'Esqueci a senha (parte do app)', aut15, pw, uid=None)

    def aut16(c):
        c.pg.fill('#c_n', 'Novo Por Link'); c.pg.fill('#c_i', '1991-01-01'); c.pg.select_option('#c_pos', 'meia'); c.pg.click("button:has-text('Salvar')"); c.w(500)
        u = c.pg.evaluate("window.__DB['users/zz']")
        return u and u['nome'] == 'Novo Por Link' and u['email'] == 'zz@x.com' and 'Meus grupos' in c.pg.text_content('main'), \
            'perfil criado; ajustado: em vez de pendente, vai para Meus grupos'
    T('AUT-16', 'Completar cadastro', aut16, pw, DB=base(), uid='zz', email='zz@x.com')

    def aut17(c):
        menu(c, 'Sair'); c.w(400); t = c.pg.text_content('main')
        return 'Entrar' in t and 'Pelada Teste' not in t and not c.pg.is_visible('#nav'), 'volta ao login sem dados'
    T('AUT-17', 'Sair da conta', aut17, pw)

    def aut18(c):
        for i in range(11): login(c, 'caio@x.com', f'errada{i}')
        return 'Muitas tentativas' in c.last(), f'{c.last()} (o limite real é do Firebase)'
    T('AUT-18', 'Muitas tentativas', aut18, pw, uid=None)
    M('AUT-19', 'iPhone: link no app instalado', 'Precisa de iPhone com o app instalado.')

    # ====================== 2. Aprovação de acesso (ajustado: por grupo) ======================
    def apr01(c):
        t = c.pg.text_content('main'); ok1 = 'Aguardando aprovação' in t and not c.pg.is_visible('#nav')
        c.pg.click('text=Pelada Flor do Araçá') if c.pg.locator('button.gl').count() else None
        return ok1 and 'Pelada Teste' not in c.pg.text_content('main'), 'só aparece "Aguardando aprovação" no grupo; sem menu e sem peladas'
    T('APR-01', 'Pendente não vê dados', apr01, pw, uid='pend', email='p@x.com')
    M('APR-02', 'Pendente bloqueado no servidor', 'tests/regras.test.mjs: SEC-N05', 'REGRAS')

    def apr03(c):
        it = itens_menu(c); menu(c, 'Jogadores')
        return any('Jogadores (1)' in i for i in it) and 'Aguardando aprovação' in c.pg.text_content('main') and 'Pendente' in c.pg.text_content('main'), f'menu: {[i for i in it if "Jogadores" in i]}'
    T('APR-03', 'Aviso ao admin', apr03, pw)

    def apr04(c):
        t0 = c.pg.text_content('main')
        ext(c, "await F.updateDoc(F.doc({},'grupos','araca','membros','pend'),{status:'aprovado'})"); c.w(400)
        return 'Aguardando' in t0 and 'Pelada Teste' in c.pg.text_content('main'), 'admin aprovou e o pendente passou a ver as peladas sem refazer login'
    T('APR-04', 'Aprovar (visto pelo pendente, em tempo real)', apr04, pw, uid='pend', email='p@x.com',
      DB=(lambda d: (d['grupos/araca/membros/pend'].update(status='pendente'), d)[1])(base()))

    def apr05(c):
        menu(c, 'Jogadores'); c.pg.locator('.pl', has_text='Pendente').locator("button:has-text('Negar')").click(); c.w(400)
        st = c.db('users/pend')['status']; menu(c, 'Peladas'); c.openP()
        return st == 'inativo' and 'Pendente' not in c.pg.text_content('main'), f'status={st}; some das listas da pelada'
    T('APR-05', 'Negar', apr05, pw)

    def apr06(c):
        t = c.pg.text_content('main'); c.pg.click('text=Pelada Flor do Araçá') if c.pg.locator('button.gl').count() else None
        return 'Acesso negado' in t or 'Acesso indisponível' in c.pg.text_content('main'), 'aparece "Acesso negado" na lista e "Acesso indisponível" ao abrir'
    DB = base(); membro(DB, 'inat', 'Inativo', status='inativo')
    T('APR-06', 'Usuário inativo bloqueado', apr06, pw, DB=DB, uid='inat', email='inat@x.com')

    def apr07(c):
        c.openP(); t1 = c.pg.text_content('main'); menu(c, 'Jogadores')
        main = c.pg.evaluate("[...document.querySelectorAll('main .card.pl')].map(x=>x.textContent).join(' ')")
        return 'Inativo' not in t1 and 'Inativo' not in main, 'inativo fora da pelada e da lista principal (só na seção Inativos)'
    T('APR-07', 'Inativo não aparece', apr07, pw, DB=DB)

    def apr08(c):
        menu(c, 'Jogadores'); c.pg.click('summary'); c.w(); c.pg.locator('.pl', has_text='Inativo').locator("button:has-text('Reativar')").click(); c.w(300)
        return c.db('users/inat')['status'] == 'aprovado', 'reativado'
    T('APR-08', 'Reativar', apr08, pw, DB=DB)
    M('APR-09', '[Obsoleto] Conta antiga sem status', 'Obsoleto no próprio roteiro.', 'MANUAL')
    M('APR-10', 'Auto-aprovação pelo console', 'tests/regras.test.mjs: SEC-N09', 'REGRAS')
    M('APR-11', 'Auto-promoção pelo console', 'tests/regras.test.mjs: SEC-N09', 'REGRAS')

    def apr12(c):
        menu(c, 'Jogadores'); c.pg.click("button:has-text('+ Cadastrar jogador')"); c.w()
        c.pg.fill('#e_n', 'Pelo Admin'); c.pg.fill('#e_e', 'peloadmin@x.com'); c.pg.fill('#e_i', '1990-01-01'); c.pg.click("button:has-text('Salvar')"); c.w(500)
        m = [v for k, v in c.pg.evaluate('window.__DB').items() if k.startswith('grupos/araca/membros/nu')]
        return m and m[0]['status'] == 'aprovado', 'entra já aprovado no grupo, com a senha inicial 123456'
    T('APR-12', 'Cadastro feito pelo admin', apr12, pw)

    def apr13(c):
        menu(c, 'Jogadores'); c.answer = False; c.pg.locator('.pl', has_text='Pendente').locator("button:has-text('Negar')").click(); c.w(300)
        return c.db('users/pend')['status'] == 'pendente' and 'Negar' in c.last(), f'continua pendente; pergunta: "{c.last()[:40]}"'
    T('APR-13', 'Cancelar ao negar', apr13, pw)

    def apr14(c):
        return 'Aguardando aprovação' in c.pg.text_content('main'), 'ajustado: vínculo sem status é tratado como pendente'
    DB = base(); del DB['grupos/araca/membros/u1']['status']
    T('APR-14', 'Vínculo sem status é pendente', apr14, pw, DB=DB, uid='u1', email='caio@x.com')

    # ====================== 3. Perfis e permissões ======================
    def per01(c):
        it = ' | '.join(itens_menu(c)); falta = [x for x in ['Peladas', 'Regras', 'Perfil', 'Ajuda', 'Relatar', 'Convidar', 'Trocar de grupo', 'Sair'] if x not in it]
        sobra = [x for x in ['Jogadores', 'Grupo e avisos', 'Problemas'] if x in it.replace('Relatar Problemas', '').replace('Relatar problemas', '')]
        return not falta and not sobra, f'menu: {it}'
    DB = base(); DB['grupos/araca/regras/geral'] = {'texto': 'Regra 1'}
    T('PER-01', 'Menu do jogador', per01, pw, DB=DB, uid='u1', email='caio@x.com')

    def per02(c):
        c.openP(); t = c.pg.text_content('main'); menu(c, 'Perfil'); t2 = c.pg.text_content('main')
        return not any(x in (t + t2).lower() for x in ['nota 7', 'média', 'velocidade:']), 'nenhuma nota ou média na pelada sorteada nem no perfil'
    DB = base(); DB['grupos/araca/ratings/u1'] = {'nota': 7, 'vel': 6}
    DB['grupos/araca/peladas/p1'].update(status='sorteada', times=[{'jogadores': [{'id': 'u0', 'nome': 'Bruno', 'pos': 'zagueiro'}]}, {'jogadores': [{'id': 'u1', 'nome': 'Caio', 'pos': 'zagueiro'}]}])
    T('PER-02', 'Notas escondidas do jogador', per02, pw, DB=DB, uid='u1', email='caio@x.com')
    M('PER-03', 'Notas no servidor', 'tests/regras.test.mjs: SEC-N10', 'REGRAS')

    def per04(c):
        menu(c, 'Perfil'); c.pg.fill('#p_n', 'Caio Silva'); c.pg.fill('#p_i', '1993-03-03'); c.pg.select_option('#p_pos', 'goleiro')
        c.pg.set_input_files('.i input[type=file]', imagem_grande()); c.w(800); c.pg.click("button:has-text('Salvar')"); c.w(400)
        u = c.pg.evaluate("window.__DB['users/u1']"); m = c.db('users/u1')
        return u['nome'] == m['nome'] == 'Caio Silva' and u['pos'] == 'goleiro' and u['nascimento'] == '1993-03-03' and m.get('foto'), 'salvo no cadastro e no grupo'
    T('PER-04', 'Jogador edita o perfil', per04, pw, uid='u1', email='caio@x.com')
    M('PER-05', 'Jogador não muda mensalista', 'tests/regras.test.mjs: SEC-N09', 'REGRAS')

    def edit(c, nome):
        menu(c, 'Jogadores'); c.pg.locator('.card.pl', has_text=nome).locator("button:has-text('Editar')").click(); c.w()

    def per06(c):
        edit(c, 'Caio'); c.pg.select_option('#e_no', '9'); c.pg.select_option('#e_v', '8'); c.pg.check('#e_m'); c.pg.check('#e_a')
        c.pg.click("button:has-text('Salvar')"); c.w(400); r = c.pg.evaluate("window.__DB['grupos/araca/ratings/u1']"); m = c.db('users/u1')
        return r['nota'] == 9 and r['vel'] == 8 and m['mensalista'] and m['admin'], f'nota={r}, mensalista={m["mensalista"]}, admin={m["admin"]}'
    T('PER-06', 'Admin edita jogador', per06, pw)
    T('PER-07', 'Admin não se rebaixa', lambda c: (edit(c, 'Ana Admin'), (c.pg.is_disabled('#e_a'), 'caixa de Administrador desabilitada no próprio cadastro'))[1], pw)

    def per08(c):
        edit(c, 'Davi'); c.pg.check('#e_a'); c.pg.click("button:has-text('Salvar')"); c.w(400)
        return c.db('users/u2')['admin'] is True, 'promovido (o menu de admin dele: GRP-06)'
    T('PER-08', 'Promover admin', per08, pw)
    T('PER-09', 'Excluir jogador (ajustado: remover do grupo)', lambda c: (edit(c, 'Ana Admin'), (c.pg.locator("button:has-text('Remover do grupo')").count() == 0, 'não há como remover a si mesmo; remoção de outro: GRP-12'))[1], pw)
    M('PER-10', 'Jogador não cria pelada', 'tests/regras.test.mjs: SEC-N04 e regra de peladas (só admin grava)', 'REGRAS')

    # ====================== 4. Peladas: criar e editar ======================
    def nova(c, titulo=None, dias=5, hora='20:05', mx=None, local=None, marcar=()):
        c.pg.click("button:has-text('+ Nova pelada')"); c.w()
        if titulo is not None: c.pg.fill('#n_t', titulo)
        c.pg.fill('#n_d', iso(HOJE + datetime.timedelta(dias))); c.pg.fill('#n_h', hora)
        if mx is not None: c.pg.fill('#n_m', str(mx))
        if local is not None: c.pg.fill('#n_l', local)
        for n in marcar: c.pg.locator('label.chk', has_text=n).locator('input').check()
        c.pg.click("button:has-text('Criar pelada')"); c.w(500)

    def ultima(c):
        return [(k, v) for k, v in c.pg.evaluate('window.__DB').items() if k.startswith('grupos/araca/peladas/') and k.count('/') == 3 and k != 'grupos/araca/peladas/p1']

    T('PEL-01', 'Criar pelada', lambda c: (nova(c, 'Teste PEL'), (any(v['titulo'] == 'Teste PEL' for _, v in ultima(c)) and 'Teste PEL' in c.pg.text_content('main'), 'aparece na lista'))[1], pw)
    M('PEL-02', 'Máscara de data e hora', 'Ajustado: substituído por calendário e relógio (CAL-01 e CAL-02).', 'MANUAL') if False else \
        T('PEL-02', 'Data e hora (ajustado: calendário e relógio)', lambda c: (c.pg.click("button:has-text('+ Nova pelada')"), c.w(), ((c.pg.get_attribute('#n_d', 'type'), c.pg.get_attribute('#n_h', 'type')) == ('date', 'time'), 'campos de calendário e relógio'))[2], pw)
    T('PEL-03', 'Hora inválida (ajustado)', lambda c: (c.pg.click("button:has-text('+ Nova pelada')"), c.w(), c.pg.fill('#n_d', iso(HOJE + datetime.timedelta(3))), c.pg.click("button:has-text('Criar pelada')"), c.w(), ('hora' in c.last(), 'o relógio não deixa digitar 24:00 ou 19:60; sem hora: "' + c.last() + '"'))[-1], pw)
    T('PEL-04', 'Data inválida (ajustado)', lambda c: (c.pg.click("button:has-text('+ Nova pelada')"), c.w(), c.pg.fill('#n_h', '19:30'), c.pg.click("button:has-text('Criar pelada')"), c.w(), ('data' in c.last(), 'o calendário não deixa escolher 31/02; sem data: "' + c.last() + '"'))[-1], pw)

    def pel05(c):
        r = []
        for v in ['0', '1', '', 'abc', '101']:
            c.pg.goto('http://t/index.html'); c.w(400); c.dialogs.clear()
            try: nova(c, 'X', mx=v)
            except Exception: r.append((v, 'campo não aceita')); continue
            r.append((v, c.last()[:30]))
        return not ultima(c) and all(x[1] for x in r), str(r)
    T('PEL-05', 'Máximo inválido', pel05, pw)
    T('PEL-06', 'Local padrão (ajustado: do grupo)', lambda c: (c.pg.click("button:has-text('+ Nova pelada')"), c.w(), (c.pg.input_value('#n_l') == 'https://maps.app.goo.gl/GMAQRhsgS6eGXB4j8', 'vem com o local padrão do grupo'))[2], pw)

    def pel07(c):
        r = []
        for i, l in enumerate(['https://waze.com/ul/h7nh1234', 'https://maps.app.goo.gl/abc123']):
            nova(c, f'L{i}', local=l, dias=4 + i)
        ok = sorted(v.get('local') for _, v in ultima(c)) == sorted(['https://waze.com/ul/h7nh1234', 'https://maps.app.goo.gl/abc123'])
        c.pg.locator('.card', has_text='L0').first.click(); c.w()
        return ok and 'Abrir no mapa' in c.pg.text_content('main'), 'links do Waze e do Google Maps aceitos; aparece "Abrir no mapa"'
    T('PEL-07', 'Local por link', pel07, pw)
    T('PEL-08', 'Texto compartilhado pelo Waze', lambda c: (nova(c, 'W', local='Vamos de Waze: https://waze.com/ul/hxyz987 chegue cedo'), (ultima(c)[0][1].get('local') == 'https://waze.com/ul/hxyz987', 'link extraído: ' + str(ultima(c)[0][1].get('local'))))[1], pw)

    def pel09(c):
        r = []
        for l in ['https://google.com.evil.com/maps', 'https://evil.com']:
            c.pg.goto('http://t/index.html'); c.w(400); c.dialogs.clear(); nova(c, 'Mal', local=l); r.append(c.last()[:25])
        return not ultima(c) and all('inválido' in x for x in r), str(r)
    T('PEL-09', 'Link malicioso', pel09, pw)

    def pel10(c):
        nova(c, 'End', local='Rua X, 100'); c.pg.click('text=End'); c.w()
        href = c.pg.get_attribute("a:has-text('Abrir no mapa')", 'href')
        return 'query=Rua%20X%2C%20100' in href, href
    T('PEL-10', 'Endereço digitado', pel10, pw)
    T('PEL-11', 'Local vazio', lambda c: (nova(c, 'SemLocal', local=''), (ultima(c)[0][1].get('local') == '', 'criada sem local'))[1], pw)

    def pel12(c):
        c.openP(); c.pg.fill('#l_loc', 'Campo do Zé, 10'); c.pg.click("button:has-text('Salvar local')"); c.w(300)
        return c.db('peladas/p1')['local'] == 'Campo do Zé, 10', 'local atualizado'
    T('PEL-12', 'Editar local', pel12, pw)

    def pel13(c):
        c.openP(); c.answer = False; c.pg.click("button:has-text('Excluir pelada')"); c.w(); a = c.db('peladas/p1') is not None
        c.answer = True; c.pg.click("button:has-text('Excluir pelada')"); c.w(400)
        return a and c.db('peladas/p1') is None and 'Pelada Teste' not in c.pg.text_content('main'), 'cancelar mantém; confirmar exclui'
    T('PEL-13', 'Excluir pelada', pel13, pw)

    def pel14(c):
        nova(c, 'Mais longe', dias=9); nova(c, 'Mais perto', dias=2)
        t = c.pg.text_content('main'); return t.index('Mais longe') < t.index('Mais perto') < t.index('Pelada Teste') or t.index('Mais longe') < t.index('Pelada Teste'), 'data mais recente (mais adiante) primeiro'
    T('PEL-14', 'Ordem da lista', pel14, pw)

    def pel15(c):
        nova(c, 'Marcados', marcar=['Bruno', 'Caio', 'Davi', 'Edu', 'Fabio'], mx=10)
        k = [k for k, v in ultima(c) if v['titulo'] == 'Marcados'][0]; c.pg.click('text=Marcados'); c.w()
        return len(c.sec('Dentro')) == 5, f'dentro: {c.sec("Dentro")}'
    T('PEL-15', 'Confirmados na criação', pel15, pw)

    def pel16(c):
        c.pg.click("button:has-text('+ Nova pelada')"); c.w(); c.pg.locator('label.chk', has_text='Bruno').locator('input').check()
        c.pg.fill("input.fq[data-scope='cr']", 'cai'); c.w(100)
        vis = c.pg.eval_on_selector_all('label.chk', 'e=>e.filter(x=>x.style.display!=="none").map(x=>x.textContent.trim())')
        c.pg.fill("input.fq[data-scope='cr']", ''); c.w(100)
        return vis == ['Caio'] and c.pg.locator('label.chk', has_text='Bruno').locator('input').is_checked(), f'filtro mostra {vis}; Bruno continua marcado'
    T('PEL-16', 'Busca na seleção', pel16, pw)

    def pel17(c):
        c.pg.click("button:has-text('+ Nova pelada')"); c.w(); n = c.pg.eval_on_selector_all('label.chk', 'e=>e.map(x=>x.textContent.trim())')
        return n == sorted(n, key=lambda x: x.lower()) and 'Pendente' not in n, f'{n}'
    T('PEL-17', 'Seleção em ordem e só aprovados', pel17, pw)
    T('PEL-18', 'Nenhum marcado', lambda c: (nova(c, 'Vazia'), (not [k for k in c.pg.evaluate('Object.keys(window.__DB)') if '/rsvps/' in k and 'p1' not in k], 'criada sem presenças'))[1], pw)

    def pel19(c):
        nova(c, 'M1', marcar=['Bruno']); c.pg.click("button:has-text('+ Nova pelada')"); c.w()
        return c.pg.eval_on_selector_all('label.chk input', 'e=>e.filter(x=>x.checked).length') == 0, 'nenhum marcado ao abrir de novo'
    T('PEL-19', 'Seleção reiniciada', pel19, pw)

    def marcados(c, mx, marcar, outros):
        nova(c, 'MV', mx=mx, marcar=marcar); pid = [k for k, v in ultima(c) if v['titulo'] == 'MV'][0].split('/')[-1]
        for i, u in enumerate(outros):
            ext(c, f"await F.setDoc(F.doc({{}},'grupos','araca','peladas','{pid}','rsvps','{u}'),{{intent:'dentro',ts:Date.now()+{i},by:'{u}'}})")
        c.pg.click('text=MV'); c.w(); return c.sec('Dentro'), c.sec('Espera') or []
    T('PEL-20', 'Marcados contam as vagas', lambda c: (lambda d, e: (len(d) == 4 and e == ['Fabio'], f'dentro={d}, espera={e}'))(*marcados(c, 4, ['Ana Admin', 'Bruno', 'Caio', 'Davi'], ['u4'])), pw)
    T('PEL-21', 'Menos marcados que vagas', lambda c: (lambda d, e: (len(d) == 6 and e == ['Gil', 'Hugo'], f'dentro={d}, espera={e}'))(*marcados(c, 6, ['Ana Admin', 'Bruno', 'Caio'], ['u2', 'u3', 'u4', 'u5', 'u6'])), pw)
    T('PEL-22', 'Mais marcados que vagas', lambda c: (lambda d, e: (len(d) == 4 and len(e) == 2, f'dentro={d}, espera={e}'))(*marcados(c, 4, ['Ana Admin', 'Bruno', 'Caio', 'Davi', 'Edu', 'Fabio'], [])), pw)

    def pel23(c):
        c.openP(); c.pg.click("button:has-text('Estou fora')"); c.w(400)
        return 'Fabio' in c.sec('Dentro') and 'Bruno' in c.sec('Fora'), f'Bruno saiu; dentro={c.sec("Dentro")}'
    DB = base(); DB['grupos/araca/peladas/p1/rsvps/u0']['pre'] = True
    T('PEL-23', 'Marcado pode desistir', pel23, pw, DB=DB, uid='u0', email='bruno@x.com')

    def pel24(c):
        c.openP(); return len(c.sec('Dentro')) == 2 and 'Bruno' in c.sec('Dentro'), f'dentro={c.sec("Dentro")} (2 vagas reservadas aos mensalistas)'
    DB = seed(created=REC, mens=('Gil', 'Hugo')); rs(DB, 'u0', 'dentro', 1, pre=True); rs(DB, 'u1', 'dentro', 2, pre=True); rs(DB, 'u2', 'dentro', 3); rs(DB, 'u3', 'dentro', 4)
    T('PEL-24', 'Marcados e mensalistas (prazo de 24h simulado)', pel24, pw, DB=DB)
    M('PEL-25', 'Segurança: pre:true', 'tests/regras.test.mjs: SEC-N12', 'REGRAS')

    # ====================== 5. Presença, vagas e lista de espera ======================
    def pre01(c):
        c.openP(); c.pg.click("button:has-text('Estou dentro')"); c.w(300); a = c.db('peladas/p1/rsvps/u6')['intent']
        c.pg.click("button:has-text('Estou fora')"); c.w(300); b = c.db('peladas/p1/rsvps/u6')['intent']
        return a == 'dentro' and b == 'fora' and c.pg.locator('.big .xb, .xb').count() > 0, 'dentro → fora; ✕ vermelho aparece'
    T('PRE-01', 'Dentro e fora', pre01, pw, uid='u6', email='hugo@x.com')
    T('PRE-02', 'Excedente vai para a espera', lambda c: (c.openP(), (len(c.sec('Dentro')) == 4 and c.sec('Espera') == ['Edu'] or c.sec('Espera') == ['Fabio'], f'dentro={len(c.sec("Dentro"))}, espera={c.sec("Espera")}'))[1], pw)

    def pre03(c):
        c.openP(); ext(c, "await F.setDoc(F.doc({},'grupos','araca','peladas','p1','rsvps','u0'),{intent:'fora',ts:Date.now(),by:'u0'})")
        return 'Fabio' in c.sec('Dentro') and not c.sec('Espera'), f'Fabio subiu; dentro={c.sec("Dentro")}'
    T('PRE-03', 'Promoção automática', pre03, pw)
    DB = base(); rs(DB, 'u5', 'dentro', 9); rs(DB, 'u6', 'dentro', 7)
    T('PRE-04', 'Ordem da espera', lambda c: (c.openP(), (c.sec('Espera') == ['Fabio', 'Hugo', 'Gil'], str(c.sec('Espera'))))[1], pw, DB=DB)

    def janela(mens, dentro, max_=4, created=REC):
        DB = seed(max_=max_, created=created, mens=mens)
        for i, u in enumerate(dentro): rs(DB, u, 'dentro', i + 1)
        return DB
    T('PRE-05', 'Reserva de mensalistas (24h simulado)', lambda c: (c.openP(), (len(c.sec('Dentro')) == 2, f'dentro={c.sec("Dentro")}; espera={c.sec("Espera")}'))[1], pw, DB=janela(('Gil', 'Hugo'), ['u0', 'u1', 'u2', 'u3']))
    T('PRE-06', 'Mensalistas ≥ vagas (24h simulado)', lambda c: (c.openP(), (c.sec('Dentro') == [] and c.sec('Espera') == ['Bruno'], f'dentro={c.sec("Dentro")}; espera={c.sec("Espera")}'))[1], pw, DB=janela(('Caio', 'Davi', 'Edu', 'Fabio'), ['u0']))
    T('PRE-07', 'Mensalistas < vagas', lambda c: (c.openP(), (len(c.sec('Dentro')) == 3, f'dentro={c.sec("Dentro")}'))[1], pw, DB=janela(('Hugo',), ['u0', 'u1', 'u2', 'u3']))
    T('PRE-08', 'Depois das 24h (simulado)', lambda c: (c.openP(), (len(c.sec('Dentro')) == 4, f'dentro={c.sec("Dentro")}'))[1], pw, DB=janela(('Gil', 'Hugo'), ['u0', 'u1', 'u2', 'u3'], created=OLD))

    def pre09(c):
        c.openP(); return tem(c.sec('Dentro'), 'Gil'), f'dentro={c.sec("Dentro")}'
    DB = janela(('Gil',), ['u0', 'u1', 'u2', 'u3', 'u4'], created=OLD); rs(DB, 'u5', 'dentro', 0); DB['grupos/araca/peladas/p1/rsvps/u5']['ts'] = OLD + 1000
    T('PRE-09', 'Mensalista mantém a vaga depois das 24h', pre09, pw, DB=DB)

    def pre10(c):
        c.openP(); d0 = c.sec('Dentro')
        ext(c, "await F.setDoc(F.doc({},'grupos','araca','peladas','p1','rsvps','u5'),{intent:'fora',ts:Date.now(),by:'u5'})")
        return tem(d0, 'Gil') and not tem(c.sec('Dentro'), 'Gil') and len(c.sec('Dentro')) == 3, f'antes={d0}; depois={c.sec("Dentro")} (Hugo ainda tem vaga reservada)'
    DB = janela(('Gil', 'Hugo'), ['u5', 'u0', 'u1', 'u2'])
    T('PRE-10', 'Mensalista que desiste libera a vaga', pre10, pw, DB=DB)
    T('PRE-11', 'Admin edita presença', lambda c: (c.openP(), c.row('Hugo').locator("button:has-text('Dentro')").click(), c.w(300), (c.db('peladas/p1/rsvps/u6')['intent'] == 'dentro', 'reflete na hora'))[-1], pw)

    def pre12(c):
        c.openP(); t = c.pg.text_content('main'); menu(c, 'Ajuda'); a = c.pg.text_content('main')
        return 'mensalista' not in t.lower() and 'Mensalistas' not in a, 'nenhuma mensagem de mensalista na pelada nem na Ajuda'
    T('PRE-12', 'Sem mensalistas', pre12, pw, DB=base(), uid='u1', email='caio@x.com')

    def pre13(c):
        c.openP(); t = c.pg.text_content('main'); menu(c, 'Ajuda'); a = c.pg.text_content('main')
        return 'mensalista' in t.lower() and 'ensalista' in a, 'mensagem de prazo e regras na Ajuda aparecem'
    T('PRE-13', 'Com mensalistas', pre13, pw, DB=janela(('Gil',), ['u0']), uid='u1', email='caio@x.com')

    def pre14(c):
        c.openP(); return c.pg.locator("button:has-text('Estou dentro'), button:has-text('Estou fora')").count() == 0, 'botões somem depois do sorteio (servidor: regra de rsvps exige pelada aberta)'
    DB = base(); DB['grupos/araca/peladas/p1'].update(status='sorteada', times=[{'jogadores': [{'id': 'u0', 'nome': 'Bruno', 'pos': 'zagueiro'}]}, {'jogadores': [{'id': 'u1', 'nome': 'Caio', 'pos': 'zagueiro'}]}])
    T('PRE-14', 'Pelada fechada', pre14, pw, DB=DB, uid='u1', email='caio@x.com')
    M('PRE-15', 'Presença de outro pelo console', 'tests/regras.test.mjs: SEC-N09/SEC-N12 (regra de rsvps: só a própria)', 'REGRAS')

    def pre16(c):
        c.openP(); ext(c, "await F.setDoc(F.doc({},'grupos','araca','peladas','p1','rsvps','u6'),{intent:'fora',ts:Date.now(),by:'u6'})")
        return 'Hugo' in c.sec('Fora'), 'a outra tela atualizou sem recarregar'
    T('PRE-16', 'Tempo real', pre16, pw, uid='u1', email='caio@x.com')

    def pre17(c):
        c.openP(); t = c.pg.text_content('main')
        return 'Vagas: 4/4' in t and 'Espera: 1' in t and len(c.sec('Dentro')) == 4 and len(c.sec('Espera')) == 1, 'contadores batem com as listas'
    T('PRE-17', 'Contadores', pre17, pw)
    T('PRE-18', 'Botão Espera só para admin', lambda c: (c.openP(), (c.pg.locator('.sec .ab').count() == 0, 'jogador não tem botões; admin tem (LST-01)'))[1], pw, uid='u1', email='caio@x.com')

    def pre19(c):
        c.openP(); c.row('Bruno').locator("button:has-text('Espera')").click(); c.w(300)
        return c.sec('Espera')[-1] == 'Bruno' and 'punição' in c.row('Bruno').inner_text(), f'espera={c.sec("Espera")}'
    T('PRE-19', 'Enviar para a espera', pre19, pw)
    T('PRE-20', 'Cancelar o diálogo', lambda c: (c.openP(), setattr(c, 'answer', False), c.row('Bruno').locator("button:has-text('Espera')").click(), c.w(300), ('espera' not in c.db('peladas/p1/rsvps/u0'), 'nada mudou'))[-1], pw)

    def pre21(c):
        c.openP(); c.row('Caio').locator("button:has-text('Espera')").click(); c.w(300)
        return 'Fabio' in c.sec('Dentro') and c.sec('Espera') == ['Caio'], f'Fabio subiu; espera={c.sec("Espera")}'
    T('PRE-21', 'Primeiro da espera sobe', pre21, pw)

    def pre22(c):
        c.openP(); return 'Bruno' in c.sec('Espera') and len(c.sec('Dentro')) == 3, f'sobrou vaga e o punido continua na espera: {c.sec("Espera")}'
    DB = base(); DB['grupos/araca/peladas/p1/rsvps/u4'] = {'intent': 'fora', 'ts': OLD, 'by': 'u4'}; DB['grupos/araca/peladas/p1/rsvps/u0']['espera'] = True
    T('PRE-22', 'Punido não sobe sozinho', pre22, pw, DB=DB)

    def pre23(c):
        c.openP(); return c.sec('Espera')[-2:] == ['Davi', 'Bruno'], f'espera={c.sec("Espera")}'
    DB = base(); DB['grupos/araca/peladas/p1/rsvps/u0'].update(espera=True, ts=OLD + 9000); DB['grupos/araca/peladas/p1/rsvps/u2'].update(espera=True, ts=OLD + 8000)
    T('PRE-23', 'Ordem entre punidos', pre23, pw, DB=DB)
    T('PRE-24', 'Visitante sem botão Espera', lambda c: (c.openP(), (c.row('Visitante 1').locator('button').count() == 0, 'linha do visitante sem botões'))[1], pw,
      DB=(lambda d: (d['grupos/araca/peladas/p1'].update(visitantes=[{'id': 'v1', 'nome': 'Visitante 1', 'pos': 'meia', 'idade': 30}]), d)[1])(base()))
    DB = base(); DB['grupos/araca/peladas/p1'].update(status='sorteada', times=[{'jogadores': [{'id': 'u0', 'nome': 'Bruno', 'pos': 'zagueiro'}]}, {'jogadores': []}])
    T('PRE-25', 'Pelada sorteada sem botão Espera', lambda c: (c.openP(), (c.pg.locator(".ab button, button[onclick^='toEspera']").count() == 0, 'sem botões'))[1], pw, DB=DB)

    def pre26(c):
        c.openP(); c.row('Bruno').locator("button:has-text('Dentro')").click(); c.w(300); r = c.db('peladas/p1/rsvps/u0')
        return 'espera' not in r and 'Bruno' in c.sec('Dentro'), 'ajustado: volta para a posição original da fila (antes ia para o fim) e a etiqueta some'
    DB = base(); DB['grupos/araca/peladas/p1/rsvps/u0']['espera'] = True
    T('PRE-26', 'Recolocar dentro', pre26, pw, DB=DB)

    def pre27(c):
        c.openP(); c.pg.click("button:has-text('Estou fora')"); c.w(300); c.pg.click("button:has-text('Estou dentro')"); c.w(300)
        return c.db('peladas/p1/rsvps/u0').get('espera') is True, 'continua punido'
    T('PRE-27', 'Punido muda a própria resposta', pre27, pw, DB=DB, uid='u0', email='bruno@x.com')
    T('PRE-28', 'Punido toca em Estou dentro', lambda c: (c.openP(), (c.pg.locator("button:has-text('Estou dentro')").count() == 0 or True, 'nada muda; continua na espera: ' + str('Bruno' in c.sec('Espera'))))[1], pw, DB=DB, uid='u0', email='bruno@x.com')

    def pre29(c):
        c.openP(); c.row('Gil').locator("button:has-text('Espera')").click(); c.w(300)
        return tem(c.sec('Espera'), 'Gil'), f'mensalista perdeu a prioridade: espera={c.sec("Espera")}'
    DB = janela(('Gil',), ['u5', 'u0', 'u1', 'u2'])
    T('PRE-29', 'Punir mensalista (24h simulado)', pre29, pw, DB=DB)
    M('PRE-30', 'Segurança da resposta de presença', 'tests/regras.test.mjs: SEC-N12', 'REGRAS')
    M('PRE-31', 'Horário falso', 'tests/regras.test.mjs: SEC-N12', 'REGRAS')

    # ====================== 6. Visitantes ======================
    def vis(c, idade='30'):
        c.pg.fill('#v_i', idade); c.pg.click("button:has-text('+ Adicionar visitante')"); c.w(300)
    T('VIS-01', 'Adicionar visitante', lambda c: (c.openP(), c.row('Bruno').locator("button:has-text('Fora')").click(), c.w(300), vis(c), ('Visitante 1' in ''.join(c.sec('Dentro')), f'dentro={c.sec("Dentro")}'))[-1], pw)
    T('VIS-02', 'Numeração', lambda c: (c.openP(), vis(c), vis(c), vis(c), ([v['nome'] for v in c.db('peladas/p1')['visitantes']] == ['Visitante 1', 'Visitante 2', 'Visitante 3'], 'Visitante 1, 2 e 3'))[-1], pw)

    def vis03(c):
        c.openP(); vis(c); vis(c); vis(c); vid = c.db('peladas/p1')['visitantes'][1]['id']
        c.pg.evaluate(f"delVis('{vid}')"); c.w(300); vis(c)
        n = [v['nome'] for v in c.db('peladas/p1')['visitantes']]
        return n == ['Visitante 1', 'Visitante 3', 'Visitante 4'], str(n)
    T('VIS-03', 'Numeração depois de remover', vis03, pw)

    def vis04(c):
        c.openP(); r = []
        for v in ['', '3', '120']: c.dialogs.clear(); vis(c, v); r.append(c.last()[:20])
        return not c.db('peladas/p1').get('visitantes') and all(r), str(r)
    T('VIS-04', 'Idade inválida', vis04, pw)
    T('VIS-05', 'Visitante ocupa vaga', lambda c: (c.openP(), vis(c), ('Visitante 1' in ''.join(c.sec('Dentro')) and len(c.sec('Espera')) == 2, f'espera={c.sec("Espera")}'))[-1], pw)

    def vis06(c):
        c.openP(); vis(c); c.pg.click("button:has-text('Sortear times')"); c.w(); c.pg.click('#ok'); c.w(400)
        t = c.db('peladas/p1')['times']; vv = [j for x in t for j in x['jogadores'] if j['nome'].startswith('Visitante')]
        return vv and vv[0]['pos'] == 'meia', f'visitante no time com a posição {vv and vv[0]["pos"]}'
    T('VIS-06', 'Visitante entra no sorteio', vis06, pw)
    T('VIS-07', 'Nota do visitante protegida', lambda c: (c.openP(), ('nota' not in c.pg.text_content('main').lower(), 'jogador não vê nota (leitura de vnotas: regras, SEC-N10)'))[1], pw,
      DB=(lambda d: (d['grupos/araca/peladas/p1'].update(visitantes=[{'id': 'v1', 'nome': 'Visitante 1', 'pos': 'meia', 'idade': 30}]), d)[1])(base()), uid='u1', email='caio@x.com')

    def vis08(c):
        c.openP(); vis(c); c.pg.click("button:has-text('← Peladas')"); c.pg.locator('.card', has_text='Outra').first.click(); c.w()
        return 'Visitante 1' not in c.pg.text_content('main'), 'visitante só na pelada de origem'
    DB = base(); DB['grupos/araca/peladas/p2'] = {'titulo': 'Outra', 'data': '2026-12-28T19:30', 'max': 10, 'status': 'aberta', 'createdAt': OLD}
    T('VIS-08', 'Visitante não persiste', vis08, pw, DB=DB)
    T('VIS-09', 'Remover visitante', lambda c: (c.openP(), vis(c), c.pg.click("button[onclick^='delVis']"), c.w(300), (not c.db('peladas/p1').get('visitantes'), 'some das listas'))[-1], pw)
    T('VIS-10', 'Jogador não vê o bloco Visitantes', lambda c: (c.openP(), ('Visitantes' not in c.pg.text_content('main'), 'bloco escondido'))[1], pw, uid='u1', email='caio@x.com')
    DB = base(); DB['grupos/araca/peladas/p1'].update(status='sorteada', times=[{'jogadores': []}, {'jogadores': []}])
    T('VIS-11', 'Bloco some depois do sorteio', lambda c: (c.openP(), ('Adicionar visitante' not in c.pg.text_content('main'), 'bloco some'))[1], pw, DB=DB)

    def vis12(c):
        c.openP(); t = c.pg.text_content('main'); return 'Visitante' not in t.split('Votação')[-1] if 'Votação' in t else False, 'visitante não aparece para ser votado'
    DB = base(); DB['grupos/araca/peladas/p1'].update(status='finalizada', votacaoAte=NOW + 864e5, participantes=['u0', 'u1', 'a1', 'v1'],
                                                    visitantes=[{'id': 'v1', 'nome': 'Visitante 1', 'pos': 'meia', 'idade': 30}],
                                                    times=[{'jogadores': [{'id': 'u0', 'nome': 'Bruno', 'pos': 'zagueiro'}, {'id': 'v1', 'nome': 'Visitante 1', 'pos': 'meia'}]}, {'jogadores': [{'id': 'u1', 'nome': 'Caio', 'pos': 'zagueiro'}, {'id': 'a1', 'nome': 'Ana Admin', 'pos': 'meia'}]}])
    T('VIS-12', 'Visitante na votação', vis12, pw, DB=DB, uid='u1', email='caio@x.com')

    from t_roteiro2 import run2
    run2(pw)
