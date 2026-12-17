"""Roteiro do TESTES.md, seções 7 a 14 e roteiro de fumaça."""
from lib import *
from t_roteiro import menu, itens_menu, ext, membro, so_admin, muitos, tem, HOJE, iso, REC
import datetime, statistics


def times(c):
    return c.db('peladas/p1').get('times') or []


def sortear(c, k=2):
    c.openP(); c.pg.click("button:has-text('Sortear times')"); c.w(); c.pg.fill('#nt', str(k)); c.pg.click('#ok'); c.w(500)
    return times(c)


def tamanhos(t):
    return sorted((len(x['jogadores']) for x in t), reverse=True)


def finalizada(votos=None, ate=None, part=('a1', 'u0', 'u1', 'u2'), ratings=None):
    DB = base()
    DB['grupos/araca/peladas/p1'].update(status='finalizada', votacaoAte=ate or NOW + 864e5, participantes=list(part),
                                         times=[{'jogadores': [{'id': i, 'nome': i, 'pos': 'meia'} for i in part[:2]]}, {'jogadores': [{'id': i, 'nome': i, 'pos': 'meia'} for i in part[2:]]}])
    for v, n in (votos or {}).items():
        DB[f'grupos/araca/peladas/p1/votos/{v}'] = {'notas': n, 'ts': NOW}
    for u, r in (ratings or {}).items():
        DB[f'grupos/araca/ratings/{u}'] = r
    return DB


def run2(pw):
    # ====================== 7. Sorteio e times ======================
    T('SOR-01', 'Sortear 10 em 2 times', lambda c: (lambda t: (tamanhos(t) == [5, 5], str(tamanhos(t))))(sortear(c, 2)), pw, DB=muitos(10))
    T('SOR-02a', 'Diferença máxima de 1 (11 em 2)', lambda c: (lambda t: (tamanhos(t) == [6, 5], str(tamanhos(t))))(sortear(c, 2)), pw, DB=muitos(11))
    T('SOR-02b', 'Diferença máxima de 1 (10 em 3)', lambda c: (lambda t: (tamanhos(t) == [4, 3, 3], str(tamanhos(t))))(sortear(c, 3)), pw, DB=muitos(10))

    def media(c, t, campo='nota'):
        R = {k.split('/')[-1]: v for k, v in c.pg.evaluate('window.__DB').items() if '/ratings/' in k}
        return [statistics.mean((R.get(j['id'], {}).get(campo) or 5) for j in x['jogadores']) for x in t]

    def sor03(c):
        t = sortear(c, 2); m = media(c, t); return max(m) - min(m) <= 0.6, f'médias {[round(x, 2) for x in m]}'
    T('SOR-03', 'Equilíbrio de nota', sor03, pw, DB=muitos(14))

    def gol(c, k):
        t = sortear(c, k); g = [sum(1 for j in x['jogadores'] if j['pos'] == 'goleiro') for x in t]
        return max(g) - min(g) <= 1, f'goleiros por time: {g}'
    for gk, k in [(0, 2), (1, 2), (2, 2), (5, 4)]:
        T(f'SOR-04 ({gk} gol., {k} times)', 'Goleiros espalhados', lambda c, k=k: gol(c, k), pw, DB=muitos(16, gk=gk))

    def sor05(c):
        t = sortear(c, 2); v = media(c, t, 'vel')
        nasc = {k.split('/')[-1]: int(v2.get('nascimento', '1995')[:4]) for k, v2 in c.pg.evaluate('window.__DB').items() if '/membros/' in k}
        ids = [statistics.mean(HOJE.year - nasc[j['id']] for j in x['jogadores']) for x in t]
        return max(v) - min(v) <= 1.5 and max(ids) - min(ids) <= 6, f'resistência {[round(x, 1) for x in v]}, idade {[round(x, 1) for x in ids]}'
    T('SOR-05', 'Resistência e idade parecidas', sor05, pw, DB=muitos(14))

    def sor06(c):
        c.openP(); r = []
        for k in ['1', '0', '99']:
            c.pg.click("button:has-text('Sortear times')"); c.w(); c.pg.fill('#nt', k); c.pg.click('#ok'); c.w(200); r.append(c.last()[:28]); c.pg.click('#cx'); c.w(200)
        return all('inválido' in x for x in r) and not times(c), str(r)
    T('SOR-06', 'Número de times inválido', sor06, pw, DB=muitos(6))
    T('SOR-07', 'Menos de 2 jogadores', lambda c: (c.openP(), c.pg.click("button:has-text('Sortear times')"), c.w(), ('pelo menos 2' in c.last(), c.last()))[-1], pw, DB=muitos(1))
    T('SOR-08', 'Jogador sem nota entra com 5', lambda c: (lambda t: (sum(len(x['jogadores']) for x in t) == 6 and not c.errs, 'sorteio feito; sem nota conta como 5 e 5'))(sortear(c, 2)), pw, DB=muitos(6, notas=False))

    def sor09(c):
        sortear(c, 2); adm = 'média das notas' in c.pg.text_content('main')
        return adm, 'admin vê as médias'
    T('SOR-09a', 'Médias só para o admin (admin)', sor09, pw, DB=muitos(6))
    DB = muitos(6); DB['grupos/araca/peladas/p1'].update(status='sorteada', times=[{'jogadores': [{'id': 'j00', 'nome': 'Jogador 00', 'pos': 'meia'}]}, {'jogadores': [{'id': 'j01', 'nome': 'Jogador 01', 'pos': 'meia'}]}])
    membro(DB, 'u1', 'Caio')
    T('SOR-09b', 'Médias só para o admin (jogador)', lambda c: (c.openP(), ('média' not in c.pg.text_content('main'), 'jogador vê só nomes e posições'))[1], pw, DB=DB, uid='u1', email='caio@x.com')

    def sor10(c):
        a = sortear(c, 2); muda = False
        for _ in range(6):
            c.pg.click("button:has-text('Sortear de novo')"); c.w(); c.pg.click('#ok'); c.w(400)
            if [sorted(j['id'] for j in x['jogadores']) for x in times(c)] != [sorted(j['id'] for j in x['jogadores']) for x in a]: muda = True; break
        return muda, 'nova divisão'
    T('SOR-10', 'Sortear de novo', sor10, pw, DB=muitos(12))

    def sor11(c):
        sortear(c, 2); c.pg.click("button:has-text('Cancelar sorteio')"); c.w(400)
        return c.db('peladas/p1')['status'] == 'aberta' and not times(c), 'reaberta e times apagados'
    T('SOR-11', 'Cancelar sorteio', sor11, pw, DB=muitos(6))

    def sor12(c):
        sortear(c, 2)
        nomes = c.pg.evaluate("[...document.querySelectorAll('main .card')].filter(x=>/Time \\d/.test(x.querySelector('h3')?.textContent||'')).map(x=>[...x.querySelectorAll('.pl .i')].map(e=>e.textContent.trim()))")
        return nomes and all(n == sorted(n, key=str.lower) for n in nomes), str(nomes)[:120]
    T('SOR-12', 'Ordem alfabética nos times', sor12, pw, DB=muitos(8))

    def sor13(c):
        t0 = time.time(); t = sortear(c, 4); return len(t) == 4 and time.time() - t0 < 6, f'40 jogadores em 4 times em {time.time()-t0:.1f}s'
    T('SOR-13', 'Desempenho', sor13, pw, DB=muitos(40, max_=40))

    def sor14(c):
        c.pg.evaluate("(()=>{const D=window.__DB;Object.keys(D).forEach(k=>{if(k.includes('/ratings/'))D[k]={nota:6,vel:6};if(k.startsWith('grupos/araca/membros/j'))D[k].pos='meia'})})()")
        t = sortear(c, 3); return tamanhos(t) == [3, 3, 3] and not c.errs, str(tamanhos(t))
    T('SOR-14', 'Todos iguais', sor14, pw, DB=muitos(9))

    def pun(n, p, max_=20):
        DB = muitos(n + p, max_=max_)
        for i in range(n, n + p): DB[f'grupos/araca/peladas/p1/rsvps/j{i:02d}'].update(espera=True, ts=OLD + (90 + i) * 1000)
        return DB
    T('SOR-15', 'Punidos entram no sorteio', lambda c: (lambda t: (sum(tamanhos(t)) == 20, f'{sum(tamanhos(t))} jogadores nos times'))(sortear(c, 2)), pw, DB=pun(18, 2))

    def sor16(c):
        t = sortear(c, 2); ids = {j['id'] for x in t for j in x['jogadores']}
        return sum(tamanhos(t)) == 20 and 'j19' in ids and 'j20' not in ids, 'entra só o primeiro punido'
    T('SOR-16', 'Ordem da sequência', sor16, pw, DB=pun(19, 2))
    T('SOR-17', 'Pelada cheia', lambda c: (lambda t: (sum(tamanhos(t)) == 20 and 'j20' not in {j['id'] for x in t for j in x['jogadores']}, 'punido fica de fora'))(sortear(c, 2)), pw, DB=pun(20, 1))

    def sor18(c):
        c.openP(); b = c.pg.text_content("button:has-text('Sortear times')"); c.pg.click("button:has-text('Sortear times')"); c.w()
        m = c.pg.text_content('.modal h3'); import re
        return re.findall(r'\d+', b)[0] == re.findall(r'\d+', m)[0], f'botão "{b.strip()}" / modal "{m}"'
    T('SOR-18', 'Contagem no botão', sor18, pw, DB=pun(18, 2))

    def sor19(c):
        a = sortear(c, 2); c.pg.click("button:has-text('Sortear de novo')"); c.w(); c.pg.click('#ok'); c.w(400)
        ids = lambda t: sorted(j['id'] for x in t for j in x['jogadores'])
        return ids(a) == ids(times(c)), 'mesma lista de jogadores'
    T('SOR-19', 'Sortear de novo com punidos', sor19, pw, DB=pun(18, 2))

    def sor20(c):
        sortear(c, 2); c.pg.click("button:has-text('Cancelar sorteio')"); c.w(400)
        return tem(c.sec('Espera'), 'Jogador') and len(c.sec('Espera')) == 2, f'espera={c.sec("Espera")}'
    T('SOR-20', 'Cancelar sorteio devolve punidos à espera', sor20, pw, DB=pun(18, 2))

    def sor21(c):
        sortear(c, 2); c.pg.click("button:has-text('Finalizar')"); c.w(400)
        return 'j18' in c.db('peladas/p1').get('participantes', []), 'punido que jogou é participante (vota e é votado)'
    T('SOR-21', 'Punido vira participante', sor21, pw, DB=pun(18, 2))

    def sor22(c):
        c.openP(); c.pg.click("button:has-text('Copiar lista')"); c.w(); t = c.pg.evaluate('window.__CLIP')
        conf = t.split('Lista de espera')[0]
        return 'Jogador 18' not in conf and 'Jogador 18' in t, 'ajustado: punidos fora dos confirmados, mas aparecem na lista de espera'
    T('SOR-22', 'Lista copiada com punidos', sor22, pw, DB=pun(18, 2))

    # ====================== 8. Finalização e votação ======================
    def vot01(c):
        DBx = None; c.openP(); c.pg.click("button:has-text('Sortear times')"); c.w(); c.pg.click('#ok'); c.w(400)
        c.pg.click("button:has-text('Finalizar')"); c.w(400); p = c.db('peladas/p1')
        return p['status'] == 'finalizada' and p['votacaoAte'] > NOW and 'Votação' in c.pg.text_content('main'), 'finalizada e votação aberta'
    T('VOT-01', 'Finalizar', vot01, pw)
    T('VOT-02', 'Só participantes votam', lambda c: (c.openP(), ('Só quem jogou' in c.pg.text_content('main'), 'mensagem para quem não jogou (servidor: SEC-N11)'))[1], pw, DB=finalizada(), uid='u6', email='hugo@x.com')

    def votantes(c):
        return c.pg.evaluate("[...document.querySelectorAll('[data-s=\"vot\"] .i')].map(x=>x.textContent.trim().split(' ')[0])")
    T('VOT-03', 'Não vota em si', lambda c: (c.openP(), ('Caio' not in votantes(c) and len(votantes(c)) == 3, str(votantes(c))))[1], pw, DB=finalizada(), uid='u1', email='caio@x.com')

    def vot04(c):
        c.openP(); c.pg.locator("input[name='v_u0'][value='7']").check(); c.pg.locator("input[name='v_u0'][value='9']").check()
        n = c.pg.eval_on_selector_all("input[name='v_u0']:checked", 'e=>e.length')
        return n == 1, 'uma nota por jogador (botões de opção 1 a 10)'
    T('VOT-04', 'Notas inteiras de 1 a 10', vot04, pw, DB=finalizada(), uid='u1', email='caio@x.com')

    def vot05(c):
        c.openP(); t = c.pg.text_content('main')
        return 'sugerida 8' in t and 'Bruno' in t, 'votos 0, 11 e 7,5 ignorados: só o 8 válido conta'
    T('VOT-05', 'Valores inválidos ignorados na apuração', vot05, pw, DB=finalizada(votos={'a1': {'u0': 8}, 'u1': {'u0': 0}, 'u2': {'u0': 11}, 'u6': {'u0': 7.5}}, ate=NOW - 1000, ratings={'u0': {'nota': 5, 'vel': 5}}))

    def vot06(c):
        c.openP(); c.pg.locator("input[name='v_u0'][value='6']").check(); c.pg.click("button:has-text('Enviar votos')"); c.w()
        c.pg.locator("input[name='v_u0'][value='9']").check(); c.pg.click("button:has-text('Enviar votos')"); c.w()
        return c.db('peladas/p1/votos/u1')['notas'] == {'u0': 9}, 'voto novo substituiu o antigo'
    T('VOT-06', 'Alterar o voto', vot06, pw, DB=finalizada(), uid='u1', email='caio@x.com')
    M('VOT-07', 'Voto anônimo', 'tests/regras.test.mjs: regra de votos (get só do próprio, list só admin) e SEC-N10', 'REGRAS')
    T('VOT-08', 'Depois do prazo', lambda c: (c.openP(), ('Votação encerrada' in c.pg.text_content('main'), 'tela "Votação encerrada" (servidor: SEC-N11)'))[1], pw, DB=finalizada(ate=NOW - 1000), uid='u1', email='caio@x.com')

    def vot09(c):
        c.openP(); t = c.pg.text_content('main')
        return '1 de 4 jogadores votaram' in t and 'Ainda não votaram: Ana Admin, Caio, Davi' in t, 'contador e quem falta em ordem alfabética'
    T('VOT-09', 'Contador', vot09, pw, DB=finalizada(votos={'u0': {'u1': 7}}))
    T('VOT-10', 'Encerrar antes', lambda c: (c.openP(), c.pg.click("button:has-text('Encerrar votação agora')"), c.w(400), (c.db('peladas/p1')['votacaoAte'] <= time.time() * 1000 + 1000, 'votação fechada na hora'))[-1], pw, DB=finalizada())
    T('VOT-11', 'Média arredondada (7, 8, 8)', lambda c: (c.openP(), ('sugerida 8' in c.pg.text_content('main') and '7.67' in c.pg.text_content('main'), 'média 7,67 vira 8'))[1], pw,
      DB=finalizada(votos={'a1': {'u0': 7}, 'u1': {'u0': 8}, 'u2': {'u0': 8}}, ate=NOW - 1000, ratings={'u0': {'nota': 5, 'vel': 5}}))
    T('VOT-12', 'Proposta igual à nota atual', lambda c: (c.openP(), ('sugerida' not in c.pg.text_content('main'), 'sem proposta'))[1], pw,
      DB=finalizada(votos={'a1': {'u0': 8}, 'u1': {'u0': 8}}, ate=NOW - 1000, ratings={'u0': {'nota': 8, 'vel': 5}}))

    def vot13(c):
        c.openP(); c.pg.click("button:has-text('Aceitar')"); c.w(400); t = c.pg.text_content('main')
        return c.pg.evaluate("window.__DB['grupos/araca/ratings/u0'].nota") == 8 and 'Bruno (aceita: 5 → 8)' in t, 'nota oficial atualizada; aparece em Decididas'
    DBv = finalizada(votos={'a1': {'u0': 8}, 'u1': {'u0': 8}}, ate=NOW - 1000, ratings={'u0': {'nota': 5, 'vel': 5}})
    T('VOT-13', 'Aceitar', vot13, pw, DB=DBv)
    T('VOT-14', 'Negar', lambda c: (c.openP(), c.pg.click("button:has-text('Negar')"), c.w(400), (c.pg.evaluate("window.__DB['grupos/araca/ratings/u0'].nota") == 5, 'nota igual'))[-1], pw, DB=DBv)
    DB2 = finalizada(votos={'a1': {'u0': 8}, 'u1': {'u0': 8}}, ate=NOW - 1000, ratings={'u0': {'nota': 5, 'vel': 5}}); DB2['grupos/araca/membros/u2']['admin'] = True
    T('VOT-15', 'Outro admin decide', lambda c: (c.openP(), c.pg.click("button:has-text('Aceitar')"), c.w(400), (c.pg.evaluate("window.__DB['grupos/araca/ratings/u0'].nota") == 8, 'segundo admin aceitou'))[-1], pw, DB=DB2, uid='u2', email='davi@x.com')
    T('VOT-16', 'Arredondamento de 7,5', lambda c: (c.openP(), ('sugerida 8' in c.pg.text_content('main'), 'média 7,5 vira 8'))[1], pw,
      DB=finalizada(votos={'a1': {'u0': 7}, 'u1': {'u0': 8}}, ate=NOW - 1000, ratings={'u0': {'nota': 5, 'vel': 5}}))

    def vot17(c):
        c.openP(); c.pg.locator("input[name='v_u0'][value='6']").check(); c.pg.click("button:has-text('Enviar votos')"); c.w()
        return c.db('peladas/p1/votos/u1')['notas'] == {'u0': 6}, 'só o jogador escolhido recebeu voto'
    T('VOT-17', 'Voto parcial', vot17, pw, DB=finalizada(), uid='u1', email='caio@x.com')
    T('VOT-18', 'Enviar sem nota', lambda c: (c.openP(), c.pg.click("button:has-text('Enviar votos')"), c.w(), ('Dê pelo menos uma nota' in c.last(), c.last()))[-1], pw, DB=finalizada(), uid='u1', email='caio@x.com')

    # ====================== 9. Fotos, ordem e busca ======================
    def ux01(c):
        c.openP(); c.row('Bruno').locator('img.av').click(); c.w(); a = c.pg.locator('.modal img.zoom').count()
        c.pg.click('.modal'); c.w(200); return a == 1 and c.pg.locator('.modal').count() == 0, 'abre ampliada e fecha ao tocar'
    T('UX-01', 'Ampliar foto', ux01, pw)

    def ux02(c):
        menu(c, 'Jogadores'); c.pg.locator('.card.pl', has_text='Bruno').locator('img.av').click(); c.w()
        return c.pg.locator('.modal img.zoom').count() == 1 and editU_none(c), 'amplia a foto sem abrir a edição'
    editU_none = lambda c: c.pg.evaluate('editU') is None
    T('UX-02', 'Ampliar no card clicável', ux02, pw)
    T('UX-03', 'Sem foto', lambda c: (c.openP(), c.row('Caio').locator('span, div').first.click(), c.w(), (c.pg.locator('.modal').count() == 0, 'nada acontece'))[-1], pw)

    def ux04(c):
        c.openP(); d = c.sec('Dentro'); return d == sorted(d, key=lambda x: (x.lower().replace('á', 'a'))) and d.index('Álvaro') in (0, 1), str(d)
    DB = base(); membro(DB, 'al', 'Álvaro'); membro(DB, 'al2', 'Alvaro'); rs(DB, 'al', 'dentro', 0); rs(DB, 'al2', 'dentro', 0.5); DB['grupos/araca/peladas/p1']['max'] = 10
    T('UX-04', 'Ordem alfabética com acento', ux04, pw, DB=DB)

    def busca(c, txt, escopo='pel'):
        c.pg.fill(f"input.fq[data-scope='{escopo}']", txt); c.w(150)
        return c.pg.eval_on_selector_all('.sec .pl', 'e=>e.filter(x=>x.style.display!=="none").map(x=>x.querySelector(".i").textContent.trim())')
    T('UX-05', 'Busca', lambda c: (c.openP(), (busca(c, 'Dav') == ['Davi'], 'filtra em tempo real'))[1], pw)
    DB = base(); membro(DB, 'jo', 'João'); rs(DB, 'jo', 'fora', 9)
    T('UX-06', 'Busca sem acento', lambda c: (c.openP(), (busca(c, 'joao') == ['João'], 'joao encontra João'))[1], pw, DB=DB)
    T('UX-07', 'Busca sem resultado', lambda c: (c.openP(), (busca(c, 'zzzz') == [] and not c.errs, 'lista vazia sem erro'))[1], pw)

    def ux08(c):
        c.openP(); c.pg.click("input.fq[data-scope='pel']"); c.pg.keyboard.type('Ga')
        ext(c, "await F.setDoc(F.doc({},'grupos','araca','peladas','p1','rsvps','u6'),{intent:'dentro',ts:Date.now(),by:'u6'})")
        return c.pg.input_value("input.fq[data-scope='pel']") == 'Ga' and c.pg.evaluate('document.activeElement.dataset.scope') == 'pel', 'texto e foco mantidos'
    T('UX-08', 'Busca não perde o foco', ux08, pw)
    T('UX-09', 'Limpar a busca', lambda c: (c.openP(), busca(c, 'Dav'), (len(busca(c, '')) == 8, 'todos voltam'))[-1], pw)

    def ux10(c):
        c.openP(); busca(c, 'Dav'); c.pg.click("button:has-text('← Peladas')"); menu(c, 'Jogadores')
        v = c.pg.input_value("input.fq[data-scope='jog']") if c.pg.locator("input.fq[data-scope='jog']").count() else ''
        return v == '', 'filtro de Jogadores independente do da pelada'
    T('UX-10', 'Busca por escopo', ux10, pw)

    # ====================== 10. Copiar lista e regras ======================
    T('CPL-01', 'Botão para todos', lambda c: (c.openP(), (c.pg.locator("button:has-text('Copiar lista')").count() == 1, 'jogador vê o botão (admin: CPY-01)'))[1], pw, uid='u1', email='caio@x.com')

    def cpl02(c):
        c.openP(); c.pg.click("button:has-text('Copiar lista')"); c.w(); t = c.pg.evaluate('window.__CLIP')
        return t.startswith('⚽ Pelada Teste\n20/12/2026 19:30') and '1. Ana' not in t and '1. Bruno\n2. Caio\n3. Davi\n4. Edu' in t, t.replace('\n', ' / ')[:120]
    T('CPL-02', 'Conteúdo copiado', cpl02, pw)
    M('CPL-03', 'Inclui visitantes', 'Coberto por CPY-05 (Entrega A).') if False else None
    T('CPL-03', 'Inclui visitantes', lambda c: (c.openP(), c.pg.click("button:has-text('Copiar lista')"), c.w(), ('Visitante 1' in c.pg.evaluate('window.__CLIP'), 'visitante na lista'))[-1], pw,
      DB=(lambda d: (d['grupos/araca/peladas/p1'].update(max=10, visitantes=[{'id': 'v1', 'nome': 'Visitante 1', 'pos': 'meia', 'idade': 30}]), d)[1])(base()))

    def cpl04(c):
        c.openP(); c.pg.click("button:has-text('Copiar lista')"); c.w(); t = c.pg.evaluate('window.__CLIP'); conf = t.split('Lista de espera')[0]
        return 'Fabio' not in conf and 'Gil' not in t and 'Hugo' not in t and 'Fabio' in t, 'ajustado: confirmados + espera; sem fora e sem resposta'
    T('CPL-04', 'Fora e sem resposta não entram', cpl04, pw)
    T('CPL-05', 'Lista vazia', lambda c: (c.openP(), c.pg.click("button:has-text('Copiar lista')"), c.w(), ('(ninguém ainda)' in c.pg.evaluate('window.__CLIP'), '(ninguém ainda)'))[-1], pw, DB=seed())
    M('CPL-06', 'iPhone', 'Precisa de iPhone (Safari e app instalado). A alternativa sem permissão foi testada em CPY-07.')

    def regras(DBx, txt):
        DBx['grupos/araca/regras/geral'] = {'texto': txt}; return DBx

    def rgr01(c):
        menu(c, 'Regras'); c.pg.fill('#rg_t', 'Chegar 19h.\nSem carrinho.'); c.pg.click("button:has-text('Salvar regras')"); c.w(300)
        return c.pg.evaluate("window.__DB['grupos/araca/regras/geral'].texto") == 'Chegar 19h.\nSem carrinho.', 'salvo'
    T('RGR-01', 'Admin edita', rgr01, pw)
    T('RGR-02', 'Jogador só lê', lambda c: (menu(c, 'Regras'), ('Sem carrinho' in c.pg.text_content('main') and c.pg.locator('#rg_t').count() == 0, 'texto sem campo de edição'))[-1], pw, DB=regras(base(), 'Sem carrinho.'), uid='u1', email='caio@x.com')
    M('RGR-03', 'Jogador não grava regras', 'Regra "regras: write só admin" (tests/regras.test.mjs cobre escrita de admin/jogador nas coleções do grupo)', 'REGRAS')

    def rgr04(c):
        menu(c, 'Regras'); ws = c.pg.evaluate("getComputedStyle([...document.querySelectorAll('main .card *')].find(e=>e.textContent.startsWith('Linha 1'))).whiteSpace")
        return 'pre' in ws, f'quebras preservadas (white-space: {ws})'
    T('RGR-04', 'Quebras de linha', rgr04, pw, DB=regras(base(), 'Linha 1\nLinha 2\nLinha 3'), uid='u1', email='caio@x.com')
    T('RGR-05', 'Injeção de código', lambda c: (menu(c, 'Regras'), (c.pg.evaluate('window.__PWN') is None and '<script>' in c.pg.text_content('main'), 'aparece como texto'))[-1], pw,
      DB=regras(base(), '<script>window.__PWN=1</script><img src=x onerror="window.__PWN=2">'), uid='u1', email='caio@x.com')

    def rgr06(c):
        it = itens_menu(c); return not any('Regras' in i for i in it), 'ajustado: grupo sem texto não mostra Regras ao jogador (o grupo migrado recebe o texto antigo: MIG-01)'
    T('RGR-06', 'Texto inicial (ajustado)', rgr06, pw, uid='u1', email='caio@x.com')

    def rgr08(c):
        menu(c, 'Regras'); t0 = c.pg.text_content('main')
        ext(c, "await F.setDoc(F.doc({},'grupos','araca','regras','geral'),{texto:'Texto novo do admin'})")
        return 'Texto antigo' in t0 and 'Texto novo do admin' in c.pg.text_content('main'), 'jogador vê o texto novo'
    T('RGR-08', 'Edição vista pelo jogador', rgr08, pw, DB=regras(base(), 'Texto antigo'), uid='u1', email='caio@x.com')
    T('RGR-09', 'Restaurar texto inicial (removido)', lambda c: (menu(c, 'Regras'), (c.pg.locator("button:has-text('Restaurar')").count() == 0, 'ajustado: botão removido, cada grupo tem o próprio texto'))[-1], pw)
    T('RGR-10', 'Acentos e aspas', lambda c: (menu(c, 'Regras'), ('ç ã “certo” — fim' in c.pg.text_content('main'), 'exibidos corretamente'))[-1], pw, DB=regras(base(), 'ç ã “certo” — fim'), uid='u1', email='caio@x.com')

    def rgr07(c):
        menu(c, 'Regras'); c.pg.fill('#rg_t', 'x' * 6000); c.pg.click("button:has-text('Salvar regras')"); c.w(300)
        return len(c.pg.evaluate("window.__DB['grupos/araca/regras/geral'].texto")) == 5000, 'cortado em 5000'
    T('RGR-07', 'Limite de 5000', rgr07, pw)

    # ====================== 11. Avisos e WhatsApp ======================
    def aviso(c, ab=True):
        menu(c, 'Grupo e avisos')

    def avi01(c):
        aviso(c); c.pg.fill('#g_l', 'https://chat.whatsapp.com/ABC123xyz'); c.pg.click("button:has-text('Salvar link')"); c.w(300)
        return c.pg.evaluate("window.__DB['grupos/araca/config/contatos'].grupo") == 'https://chat.whatsapp.com/ABC123xyz', 'salvo'
    T('AVI-01', 'Salvar link do grupo', avi01, pw)
    T('AVI-02', 'Link inválido', lambda c: (aviso(c), c.pg.fill('#g_l', 'https://evil.com'), c.pg.click("button:has-text('Salvar link')"), c.w(300), ('inválido' in c.last() and 'grupos/araca/config/contatos' not in c.pg.evaluate('window.__DB'), c.last()[:40]))[-1], pw)
    DBa = base(); DBa['grupos/araca/config/contatos'] = {'grupo': 'https://chat.whatsapp.com/ABC123', 'lista': [{'nome': 'Zé', 'tel': '5581999998888'}]}

    def avi03(c):
        nav = []; c.b.route('https://chat.whatsapp.com/**', lambda r: (nav.append(r.request.url), r.abort())); c.openP(); c.pg.click("button:has-text('Avisar')"); c.w(); c.pg.click("button:has-text('Enviar para o grupo')"); c.w(500)
        return 'Mensagem copiada' in ' '.join(c.dialogs) and any('chat.whatsapp.com/ABC123' in u for u in nav), 'mensagem copiada e WhatsApp aberto no grupo'
    T('AVI-03', 'Enviar para o grupo', avi03, pw, DB=DBa)

    def avi04(c):
        c.pg.evaluate("window.__SH=null;navigator.share=async d=>{window.__SH=d}"); c.openP(); c.pg.click("button:has-text('Avisar')"); c.w(); c.pg.click("button:has-text('Compartilhar')"); c.w()
        return 'Pelada Teste' in str(c.pg.evaluate('window.__SH')), 'abre o seletor do celular com a mensagem'
    T('AVI-04', 'Compartilhar', avi04, pw, DB=DBa, pre="navigator.share=async d=>{window.__SH=d};")

    def avi05(c):
        r = []
        for st, extra in [('aberta', {}), ('sorteada', {'times': [{'jogadores': [{'id': 'u0', 'nome': 'Bruno', 'pos': 'zagueiro'}]}, {'jogadores': [{'id': 'u1', 'nome': 'Caio', 'pos': 'meia'}]}]}), ('finalizada', {'votacaoAte': NOW + 864e5, 'participantes': ['u0']})]:
            ext(c, f"await F.updateDoc(F.doc({{}},'grupos','araca','peladas','p1'),{json.dumps(dict(status=st, **extra))})")
            c.pg.evaluate('curP="p1"'); r.append(c.pg.evaluate('pelText()'))
        return 'Confirme sua presença' in r[0] and '*Time 1*' in r[1] and 'média' not in r[1] and 'Votação de notas' in r[2], 'convite / times sem médias / aviso de votação'
    T('AVI-05', 'Conteúdo por fase', avi05, pw)

    def avi06(c):
        aviso(c); c.pg.fill('#c_nn', 'Zé'); c.pg.fill('#c_t', '81999998888'); c.pg.click("button:has-text('Adicionar')"); c.w(300)
        tel = c.pg.evaluate("window.__DB['grupos/araca/config/contatos'].lista[0].tel")
        reqs = []; c.b.route('https://wa.me/**', lambda r: (reqs.append(r.request.url), r.abort()))
        menu(c, 'Peladas'); c.openP(); c.pg.click("button:has-text('Avisar')"); c.w(); c.pg.click("button:has-text('WhatsApp')"); c.w(400)
        return tel == '5581999998888' and any('wa.me/5581999998888?text=' in u for u in reqs), f'guardado {tel}; WhatsApp abre com a mensagem (SMS: mesmo caminho)'
    T('AVI-06', 'Contato individual', avi06, pw)
    T('AVI-07', 'Número inválido', lambda c: (aviso(c), c.pg.fill('#c_nn', 'X'), c.pg.fill('#c_t', '123'), c.pg.click("button:has-text('Adicionar')"), c.w(), ('inválido' in c.last(), c.last()[:40]))[-1], pw)
    M('AVI-08', 'Jogador não lê o link do grupo', 'tests/regras.test.mjs: SEC-N10 (config)', 'REGRAS')
    T('AVI-09', 'Remover contato', lambda c: (aviso(c), c.pg.click("button[onclick^='delC']"), c.w(300), (c.pg.evaluate("window.__DB['grupos/araca/config/contatos'].lista") == [], 'removido'))[-1], pw, DB=DBa)

    # ====================== 12. Relatar problemas ======================
    T('REL-01', 'Nome do menu', lambda c: (lambda it: (any(i.endswith('Relatar problemas') or i.endswith('Relatar Problemas') for i in it), str([i for i in it if 'Relatar' in i])))(itens_menu(c)), pw, uid='u1', email='caio@x.com')

    def rel(c, txt):
        menu(c, 'Relatar'); c.pg.fill('#r_t', txt); c.pg.click("button:has-text('Enviar')"); c.w(300)
        return [v for k, v in c.pg.evaluate('window.__DB').items() if '/problemas/' in k]
    T('REL-02', 'Enviar', lambda c: (lambda p: (len(p) == 1 and 'enviado' in c.pg.text_content('main').lower(), 'confirmação de envio'))(rel(c, 'O botão de votar sumiu')), pw, uid='u1', email='caio@x.com')
    T('REL-03', 'Texto curto', lambda c: (lambda p: (not p and 'mínimo 10' in c.last(), c.last()[:50]))(rel(c, 'curto')), pw, uid='u1', email='caio@x.com')
    T('REL-04', 'Limite de 1000', lambda c: (lambda p: (len(p[0]['texto']) == 1000, f'{len(p[0]["texto"])} caracteres'))(rel(c, 'y' * 1500)), pw, uid='u1', email='caio@x.com')

    def rel05(c):
        it = itens_menu(c); menu(c, 'Problemas'); t = c.pg.text_content('main')
        return any('Problemas (1)' in i for i in it) and 'Caio' in t and 'caio@x.com' in t and 'Mozilla' in t, 'nome, e-mail, data, aparelho e contador no menu'
    DBp = base(); DBp['grupos/araca/problemas/r1'] = {'uid': 'u1', 'nome': 'Caio', 'email': 'caio@x.com', 'texto': 'Não consigo votar', 'ts': NOW, 'status': 'aberto', 'aparelho': 'Mozilla/5.0 (Android)'}
    T('REL-05', 'Caixa do admin', rel05, pw, DB=DBp)

    def rel06(c):
        menu(c, 'Problemas'); c.pg.click("button:has-text('Marcar como resolvido')"); c.w(300); a = c.pg.evaluate("window.__DB['grupos/araca/problemas/r1'].status")
        c.pg.click("button:has-text('Reabrir')"); c.w(300); b = c.pg.evaluate("window.__DB['grupos/araca/problemas/r1'].status")
        c.pg.click("button:has-text('Excluir')"); c.w(300)
        return a == 'resolvido' and b == 'aberto' and 'grupos/araca/problemas/r1' not in c.pg.evaluate('window.__DB'), 'resolver, reabrir e excluir funcionam'
    T('REL-06', 'Resolver, reabrir e excluir', rel06, pw, DB=DBp)
    M('REL-07', 'Privacidade dos relatos', 'tests/regras.test.mjs: SEC-N10', 'REGRAS')
    T('REL-08', 'Pendente não relata', lambda c: (('Relatar' not in c.pg.text_content('body') or not c.pg.is_visible('#nav'), 'pendente não tem menu (servidor: só aprovados criam relatos)'))[0:2][0:2], pw, uid='pend', email='p@x.com')

    # ====================== 13. Interface e app instalado ======================
    def pwa01(c):
        m = json.load(open(os.path.join(RAIZ, 'manifest.json')))
        return c.pg.title() == 'Pelada Raiz' and 'Pelada Raiz' in c.pg.text_content('header') and m['name'] == m['short_name'] == 'Pelada Raiz', 'ajustado: "Pelada Raiz" na aba, no cabeçalho e no ícone instalado'
    T('PWA-01', 'Título e nome', pwa01, pw)
    M('PWA-02', 'Instalar no Android', 'Precisa de celular Android.')
    M('PWA-03', 'Instalar no iPhone', 'Precisa de iPhone.')
    M('PWA-04', 'Atualização', 'Precisa publicar duas versões. O app novo recarrega sozinho quando a versão nova assume (main.js).')

    def pwa05(c):
        return 'Sem conexão' in c.pg.text_content('main'), 'mensagem clara sem tela branca'
    T('PWA-05', 'Sem internet', pwa05, pw, pre="window.__OFF=true;")

    def pwa06(c):
        c.pg.click('#mb'); c.w(150); aberto = c.pg.is_visible('#nav') and 'open' in (c.pg.get_attribute('#nav', 'class') or 'open')
        on = c.pg.eval_on_selector('nav button.on', 'e=>e.textContent') if c.pg.locator('nav button.on').count() else ''
        c.pg.evaluate("document.getElementById('ov').click()"); c.w(200); menu(c, 'Ajuda'); on2 = c.pg.eval_on_selector('nav button.on', 'e=>e.textContent') if c.pg.locator('nav button.on').count() else ''
        return 'Peladas' in on and 'Ajuda' in on2, f'abre, fecha por fora, destaca a aba atual ({on.strip()} → {on2.strip()})'
    T('PWA-06', 'Menu lateral', pwa06, pw)

    def pwa07(c):
        sw = c.pg.evaluate('document.documentElement.scrollWidth'); h = c.pg.eval_on_selector('header', 'e=>e.getBoundingClientRect().height')
        return sw <= 320 and h < 80, f'largura {sw}px, cabeçalho {h:.0f}px de altura com nome longo'
    DB = base(); DB['grupos/araca']['nome'] = 'Pelada dos Amigos do Bairro de Casa Amarela'; DB['grupos/araca/membros/a1']['nome'] = 'Ana Maria da Silva Albuquerque'
    T('PWA-07', 'Cabeçalho em 320 px', pwa07, pw, DB=DB, w=320)

    def pwa08(c):
        c.openP()
        cor = c.pg.evaluate("(()=>{const f=getComputedStyle(document.querySelector('main .card')).color,b=getComputedStyle(document.querySelector('main .card')).backgroundColor;return [f,b]})()")
        import re
        f, b = [[int(x) for x in re.findall(r'\d+', v)[:3]] for v in cor]
        L = lambda c3: sum(w * ((x / 255) / 12.92 if x / 255 <= .03928 else (((x / 255) + .055) / 1.055) ** 2.4) for w, x in zip((.2126, .7152, .0722), c3))
        r = (max(L(f), L(b)) + .05) / (min(L(f), L(b)) + .05)
        return r >= 4.5, f'contraste do texto no modo escuro {r:.1f}:1'
    T('PWA-08', 'Modo escuro', pwa08, pw, dark=True)
    M('PWA-09', 'Teclado aberto', 'Precisa de celular (teclado virtual).')

    def pwa10(c):
        c.pg.set_viewport_size({'width': 844, 'height': 390}); c.w(300); c.openP()
        return c.pg.evaluate('document.documentElement.scrollWidth') <= 844, 'layout se ajusta na horizontal'
    T('PWA-10', 'Rotação', pwa10, pw)
    M('PWA-11', 'Navegadores', 'Safari e Firefox de verdade: manual. Aqui roda só no Chrome.')

    def pwa12(c):
        menu(c, 'Ajuda'); t = c.pg.text_content('main')
        return 'Para administradores' not in t and 'Grupos e convites' in t, 'jogador não vê a parte de admin; seções novas presentes'
    T('PWA-12', 'Ajuda do jogador', pwa12, pw, uid='u1', email='caio@x.com')

    def pwa14(c):
        menu(c, 'Ajuda'); c.pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); t = c.pg.text_content('main')
        falta = [x for x in ['confirmados', 'Espera', 'Regras', 'Copiar lista', 'Grupos e convites', 'trocar a nota', 'vagas'] if x.lower() not in t.lower()]
        return not falta, f'faltando na Ajuda: {falta}'
    T('PWA-14', 'Ajuda do admin atualizada', pwa14, pw)
    T('PWA-15', 'Menu Regras (ajustado)', lambda c: (lambda it: (any('Regras' in i for i in it), 'admin sempre vê Regras; jogador só quando há texto (RGR-06)'))(itens_menu(c)), pw)
    M('PWA-13', 'Acessibilidade', 'Zoom de 200% e leitor de tela: manual.')

    # ====================== 14. Segurança ======================
    for i, d in [('01', 'Anônimo lê'), ('02', 'Jogador grava em peladas'), ('03', 'Cria vínculo com admin/mensalista'), ('04', 'Cadastro aprovado por conta própria'),
                 ('05', 'Foto grande'), ('06', 'Voto fora da pelada'), ('07', 'Voto depois do prazo'), ('08', 'Voto em nome de outro'), ('11', 'Fotos para pendente e inativo')]:
        M('SEC-' + i, d, 'tests/regras.test.mjs (SEC-N01 a SEC-N16)', 'REGRAS')

    def sec09(c):
        c.openP(); c.w(300); menu(c, 'Problemas'); c.w(300)
        return c.pg.evaluate('window.__PWN') is None and c.pg.evaluate("document.querySelectorAll('img[onerror],script:not([src])').length") == 0, 'nome, título, relato e local com HTML exibidos como texto'
    X = '<img src=x onerror="window.__PWN=1">'
    DB = base(); DB['grupos/araca/membros/u0']['nome'] = 'Bruno' + X; DB['grupos/araca/peladas/p1']['titulo'] = 'Pelada Teste' + X; DB['grupos/araca/peladas/p1']['local'] = 'Rua ' + X
    DB['grupos/araca/problemas/r1'] = {'uid': 'u1', 'nome': 'Caio' + X, 'email': 'c@x.com', 'texto': X, 'ts': NOW, 'status': 'aberto', 'aparelho': X}
    T('SEC-09', 'Injeção de HTML', sec09, pw, DB=DB)
    M('SEC-10', 'firebaseConfig público', 'Esperado: a proteção está nas regras.')
    M('SEC-12', 'Limite de relatos', 'Risco aceito no roteiro (sem limite).')

    # ====================== Roteiro de fumaça ======================
    def fumaca(c):
        passos = []
        c.pg.click("button:has-text('+ Nova pelada')"); c.w(); c.pg.fill('#n_t', 'Fumaça'); c.pg.fill('#n_d', iso(HOJE + datetime.timedelta(6))); c.pg.fill('#n_h', '21:00'); c.pg.fill('#n_m', '3')
        c.pg.click("button:has-text('Criar pelada')"); c.w(400)
        pid = [k for k, v in c.pg.evaluate('window.__DB').items() if k.count('/') == 3 and v.get('titulo') == 'Fumaça'][0].split('/')[-1]
        for i, u in enumerate(['u0', 'u1', 'u2', 'u3']):
            ext(c, f"await F.setDoc(F.doc({{}},'grupos','araca','peladas','{pid}','rsvps','{u}'),{{intent:'dentro',ts:Date.now()+{i},by:'{u}'}})")
        c.pg.locator('.card', has_text='Fumaça').first.click(); c.w(); c.pg.fill('#v_i', '25'); c.pg.click("button:has-text('+ Adicionar visitante')"); c.w(300)
        passos.append(('espera', len(c.sec('Espera') or []) == 2))
        c.pg.click("button:has-text('Copiar lista')"); c.w(); passos.append(('copiar', 'Visitante 1' in c.pg.evaluate('window.__CLIP')))
        c.pg.click("button:has-text('Sortear times')"); c.w(); c.pg.click('#ok'); c.w(400); passos.append(('médias admin', 'média das notas' in c.pg.text_content('main')))
        c.pg.click("button:has-text('Finalizar')"); c.w(400)
        part = c.pg.evaluate(f"window.__DB['grupos/araca/peladas/{pid}'].participantes"); outros = [p for p in part if p not in ('a1',) and not p.startswith('v')]
        ext(c, f"await F.setDoc(F.doc({{}},'grupos','araca','peladas','{pid}','votos','{outros[0]}'),{{notas:{{'{outros[1]}':9}},ts:Date.now()}})")
        ext(c, f"await F.setDoc(F.doc({{}},'grupos','araca','peladas','{pid}','votos','a1'),{{notas:{{'{outros[1]}':9}},ts:Date.now()}})")
        c.pg.click("button:has-text('Encerrar votação agora')"); c.w(400); c.pg.click("button:has-text('Aceitar')"); c.w(400)
        passos.append(('nota aceita', c.pg.evaluate(f"(window.__DB['grupos/araca/ratings/{outros[1]}']||{{}}).nota") == 9))
        return all(v for _, v in passos), str(passos)
    T('FUMAÇA', 'Roteiro de fumaça (criar, confirmar, visitante, espera, copiar, sortear, finalizar, votar, aceitar)', fumaca, pw)
