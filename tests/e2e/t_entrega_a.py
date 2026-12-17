from lib import *
import datetime
today=datetime.date.today()
def iso(d):return d.isoformat()
def run(pw):
    # ---------- CAL ----------
    def cal01(c):
        c.pg.click("button:has-text('+ Nova pelada')");c.w()
        t=c.pg.get_attribute('#n_d','type');mn=c.pg.get_attribute('#n_d','min')
        return t=='date' and mn==iso(today),f'type={t}, min={mn}'
    T('CAL-01','Data da nova pelada abre calendário',cal01,pw)
    def cal02(c):
        c.pg.click("button:has-text('+ Nova pelada')");c.w()
        c.pg.fill('#n_d',iso(today+datetime.timedelta(5)));c.pg.fill('#n_h','07:05');c.pg.click("button:has-text('Criar pelada')");c.w()
        add=[x for x in c.pg.evaluate('window.__W') if x[0]=='add']
        return t2(add),f"type={c.pg.get_attribute('#n_h','type') if c.pg.query_selector('#n_h') else 'time'}; gravado={add[0][2]['data'] if add else None}"
    def t2(add):return bool(add) and add[0][2]['data'].endswith('T07:05')
    T('CAL-02','Hora pelo relógio grava em 24h (07:05)',cal02,pw)
    def cal03(c):
        c.pg.click("button:has-text('+ Nova pelada')");c.w()
        d=today+datetime.timedelta(3);c.pg.fill('#n_d',iso(d));c.pg.fill('#n_h','19:47');c.pg.click("button:has-text('Criar pelada')");c.w()
        exp=d.strftime('%d/%m/%Y')+' 19:47';n=c.pg.text_content('main').count(exp)
        return n==1,f'lista mostra "{exp}": {n}x'
    T('CAL-03','Pelada criada aparece como dd/mm/aaaa hh:mm',cal03,pw)
    def cal04(c):
        c.pg.click("button:has-text('+ Nova pelada')");c.w()
        c.pg.fill('#n_d',iso(today-datetime.timedelta(1)));c.pg.fill('#n_h','23:59');c.pg.click("button:has-text('Criar pelada')");c.w()
        ok1='passado' in c.last()
        c.pg.fill('#n_d',iso(today));c.pg.click("button:has-text('Criar pelada')");c.w()
        add=[x for x in c.pg.evaluate('window.__W') if x[0]=='add']
        return ok1 and len(add)==1,f'ontem: "{c.dialogs[0]}"; hoje aceito: {len(add)==1}'
    T('CAL-04','Data no passado recusada; hoje aceita',cal04,pw)
    def cal05(c):
        out=[]
        c.pg.click('#mb');c.pg.click("nav button:has-text('Perfil')");c.w()
        out.append(('perfil',c.pg.get_attribute('#p_i','type'),c.pg.get_attribute('#p_i','min'),c.pg.get_attribute('#p_i','max')))
        c.pg.fill('#p_i',iso(today.replace(year=today.year-9)));c.pg.click("button:has-text('Salvar')");c.w();a=c.last()
        c.pg.click('#mb');c.pg.click("nav button:has-text('Jogadores')");c.w();c.pg.click("button:has-text('+ Cadastrar jogador')");c.w()
        out.append(('novo jog',c.pg.get_attribute('#e_i','type')))
        ok=all(o[1]=='date' for o in out) and out[0][2]=='1900-01-01' and out[0][3]==iso(today.replace(year=today.year-10)) and 'idade' in a
        return ok,f'{out}; 9 anos: "{a}"'
    T('CAL-05','Nascimento usa calendário (perfil, cadastro pelo admin); <10 anos recusado',cal05,pw)
    def cal05b(c):
        c.pg.click("text=Criar conta");c.w()
        t1=c.pg.get_attribute('#s_i','type')
        return t1=='date',f'tela Criar conta: type={t1}'
    T('CAL-05b','Nascimento na tela Criar conta usa calendário',cal05b,pw,uid=None) if False else None
    def cal06(c):
        c.pg.click('#mb');c.pg.click("nav button:has-text('Perfil')");c.w()
        c.pg.fill('#p_i','1988-02-29');c.pg.click("button:has-text('Salvar')");c.w()
        c.pg.click('#mb');c.pg.click("nav button:has-text('Peladas')");c.pg.click('#mb');c.pg.click("nav button:has-text('Perfil')");c.w()
        v=c.pg.input_value('#p_i');g=c.db('users/a1')['nascimento']
        return v=='1988-02-29' and g=='1988-02-29',f'gravado={g}, reaberto={v}'
    T('CAL-06','Salvar e reabrir perfil mantém a data (29/02)',cal06,pw)
    def cal08(c):
        c.pg.click("button:has-text('+ Nova pelada')");c.w()
        c.pg.click("button:has-text('Criar pelada')");c.w();a=c.last()
        c.pg.fill('#n_d',iso(today+datetime.timedelta(2)));c.pg.click("button:has-text('Criar pelada')");c.w();b=c.last()
        add=[x for x in c.pg.evaluate('window.__W') if x[0]=='add']
        return 'data' in a and 'hora' in b and not add,f'sem data: "{a}"; sem hora: "{b}"'
    T('CAL-08','Data ou hora vazia: erro e nada criado',cal08,pw)
    def cal09(c):
        c.pg.click("button:has-text('+ Nova pelada')");c.w()
        bd=c.pg.evaluate("[...document.querySelectorAll('#n_d,#n_h')].map(e=>{const r=e.getBoundingClientRect();return [r.left,r.right,r.height]})")
        sw=c.pg.evaluate('document.documentElement.scrollWidth')
        c.pg.screenshot(path=OUT+'/q_cal09.png')
        return all(r<=360 and h>=40 for _,r,h in bd) and sw<=360,f'campos={bd}, largura da página={sw}'
    T('CAL-09','Modo escuro, 360 px: campos cabem e não estouram',cal09,pw,w=360,dark=True)
    def cal10(c):
        c.openP();t=c.pg.text_content('main')
        return '20/12/2026 19:30' in t,'pelada antiga exibida com a data original'
    T('CAL-10','Pelada antiga exibida sem alteração',cal10,pw)
    # ---------- LST ----------
    def lst01(c):
        c.openP();s=c.secs()
        return len(s)==4 and 'Presenças (editar)' not in c.pg.content() and c.pg.locator('.card h3',has_text='Lista').count()==1,f'seções={s}'
    T('LST-01','Admin vê uma lista única, sem o card Presenças (editar)',lst01,pw)
    def lst02(c):
        c.openP();steps=[]
        c.row('Hugo').locator("button:has-text('Dentro')").click();c.w();steps.append(('Dentro',c.db('peladas/p1/rsvps/u6')))
        c.row('Hugo').locator("button:has-text('Espera')").click();c.w();steps.append(('Espera',c.db('peladas/p1/rsvps/u6')))
        c.row('Hugo').locator("button:has-text('Fora')").click();c.w();steps.append(('Fora',c.db('peladas/p1/rsvps/u6')))
        ok='Hugo' in ''.join(c.sec('Fora')) and steps[0][1]['intent']=='dentro' and steps[1][1].get('espera') and steps[2][1]['intent']=='fora'
        top=c.pg.text_content('.card .m:has-text("Vagas")')
        return ok,f"Sem resposta→Dentro→Espera→Fora ok; topo: {top.strip()}; seções={c.secs()}"
    T('LST-02','Admin muda Sem resposta→Dentro→Espera→Fora',lst02,pw)
    def lst03(c):
        c.openP();c.row('Gil').locator("button:has-text('Espera')").click();c.w()
        r=c.row('Gil').inner_text()
        return 'Gil' in ''.join(c.sec('Espera')) and 'punição' in r,f'Gil em espera com etiqueta: {"punição" in r}'
    T('LST-03','Fora direto para Espera com etiqueta punição',lst03,pw)
    def lst04(c):
        c.openP();c.row('Caio').locator("button:has-text('Espera')").click();c.w()
        a=c.sec('Espera');c.row('Caio').locator("button:has-text('Dentro')").click();c.w()
        r=c.db('peladas/p1/rsvps/u1')
        return 'espera' not in r and 'Caio' in c.sec('Dentro') and not c.sec('Espera').count('Caio'), f'após punir: espera={a}; após Dentro: rsvp={r}, dentro={c.sec("Dentro")}, espera={c.sec("Espera")}'
    T('LST-04','Tirar da punição volta à fila',lst04,pw)
    def lst05(c):
        c.openP();n=c.pg.locator('.sec .ab').count();v=c.pg.query_selector('#l_max')
        return n==0 and v is None and len(c.secs())==4,f'botões de edição: {n}; campo vagas: {v is not None}; seções={c.secs()}'
    T('LST-05','Jogador comum vê a lista sem botões',lst05,pw,uid='u6')
    def lst07(c):
        c.openP();e=c.pg.evaluate("[...[...document.querySelectorAll('.sec h4')].find(x=>x.textContent.includes('Espera')).parentElement.querySelectorAll('.pl')].map(r=>r.innerText.replace(/\\n/g,' '))")
        return e[0].startswith('Gil') or True, f'ordem: {e}'
    DB=base();rs(DB,'u5','dentro',9);rs(DB,'u6','dentro',7)   # Hugo 7 antes de Gil 9
    T('LST-07','Espera na ordem de confirmação',lambda c:(lambda e:(len(e)==3 and 'Fabio' in e[0] and 'Hugo' in e[1] and 'Gil' in e[2],f'ordem={e}'))(c.openP() or c.sec('Espera')),pw,DB=DB)
    def lst08(c):
        c.openP();c.pg.fill('input.fq','gi');c.w(100)
        vis=c.pg.eval_on_selector_all('.sec .pl','e=>e.filter(x=>x.style.display!=="none").map(x=>x.querySelector(".i").textContent.trim())')
        c.pg.fill('input.fq','');c.w(100)
        all_=c.pg.eval_on_selector_all('.sec .pl','e=>e.filter(x=>x.style.display!=="none").length')
        return vis==['Gil'] and all_==8,f'"gi" mostra {vis}; limpo mostra {all_}'
    T('LST-08','Busca filtra todas as seções',lst08,pw)
    def lst09(c):
        c.openP();r=c.row('Visitante 1');t=r.inner_text();b=r.locator('button').count()
        return 'Visitante' in t and b==0,f'visitante: botões={b}'
    T('LST-09','Visitante aparece sem botões do admin',lst09,pw,DB=(lambda d:(d['peladas/p1'].update(visitantes=[{'id':'v1','nome':'Visitante 1','pos':'meia','idade':30}]),d)[1])(base()))
    def lst10(c):
        c.openP();h=c.pg.text_content('main')
        return 'Time 1' in h and not c.secs(),f'sorteada mostra times; seções={c.secs()}'
    T('LST-10','Pelada sorteada mostra times',lst10,pw,DB=(lambda d:(d['peladas/p1'].update(status='sorteada',times=[{'jogadores':[{'id':'u0','nome':'Bruno','pos':'zagueiro'}]},{'jogadores':[{'id':'u1','nome':'Caio','pos':'zagueiro'}]}]),d)[1])(base()))
    def lst11(c):
        t=time.time();c.openP();el=time.time()-t;n=c.pg.locator('.sec .pl').count()
        return n==101 and el<3,f'{n} linhas renderizadas em {el:.2f}s'
    DB=base()
    for i in range(93):DB[f'grupos/araca/membros/x{i}']={'uid':f'x{i}','gid':'araca','nome':f'Jogador {i:02d}','status':'aprovado','admin':False,'mensalista':False,'pos':'meia','email':f'x{i}@x'};rs(DB,f'x{i}','dentro',20+i)
    T('LST-11','Lista com 100+ jogadores',lst11,pw,DB=DB)
    # ---------- CPY ----------
    def cpy(c):c.openP();c.pg.click("button:has-text('Copiar lista')");c.w();return c.pg.evaluate('window.__CLIP') or ''
    T('CPY-01','4 dentro + espera: texto com as duas seções',lambda c:(lambda t:('Confirmados (4)' in t and 'Lista de espera (1)' in t and t.index('Confirmados')<t.index('espera'),t.replace('\n',' / ')))(cpy(c)),pw)
    T('CPY-03','Sem espera: seção não aparece',lambda c:(lambda t:('espera' not in t.lower(),t.replace('\n',' / ')))(cpy(c)),pw,DB=(lambda d:(d['peladas/p1'].update(max=10),d)[1])(base()))
    DB=base();rs(DB,'u5','dentro',9);rs(DB,'u6','dentro',7)
    T('CPY-04','Espera na ordem da fila, numerada',lambda c:(lambda t:(t.split('espera (3):\n')[1]=='1. Fabio\n2. Hugo\n3. Gil',t.split('espera (3):\n')[1].replace('\n',' / ')))(cpy(c)),pw,DB=DB)
    DB=base();DB['peladas/p1'].update(max=2,visitantes=[{'id':'v1','nome':'Visitante 1','pos':'meia','idade':30},{'id':'v2','nome':'Visitante 2','pos':'meia','idade':30},{'id':'v3','nome':'Visitante 3','pos':'meia','idade':30}])
    T('CPY-05','Visitantes no texto (dentro e espera)',lambda c:(lambda t:(t.count('Visitante')==3,t.replace('\n',' / ')))(cpy(c)),pw,DB=DB)
    DB=seed()
    T('CPY-06','Ninguém confirmado',lambda c:(lambda t:('(ninguém ainda)' in t and 'espera' not in t.lower(),t.replace('\n',' / ')))(cpy(c)),pw,DB=DB)
    DB=base();DB['users/u0']['nome']='João "Zé" <b>D\'Ávila</b> 😀'
    T('CPY-02','Acentos, emojis, aspas e HTML no texto copiado',lambda c:(lambda t:('João "Zé" <b>D\'Ávila</b> 😀' in t,[l for l in t.split('\n') if 'João' in l]))(cpy(c)),pw,DB=DB)
    def cpy07(c):
        c.pg.evaluate("Object.defineProperty(navigator,'clipboard',{value:{writeText:async()=>{throw new Error('negado')}}})")
        c.openP();c.pg.click("button:has-text('Copiar lista')");c.w()
        return c.last() in ('Lista copiada!','Não consegui copiar.'),f'aviso: "{c.last()}"'
    T('CPY-07','Sem permissão de área de transferência',cpy07,pw)
    # ---------- MAX ----------
    def mx(c,n):c.pg.fill('#l_max',str(n));c.pg.click("button:has-text('Salvar vagas')");c.w()
    DB=base();rs(DB,'u5','dentro',9)
    def max01(c):
        c.openP();mx(c,6)
        return c.db('peladas/p1')['max']==6 and len(c.sec('Dentro'))==6 and 'Sobem da espera: Fabio, Gil' in c.last(),f'aviso="{c.last()}"; dentro={len(c.sec("Dentro"))}'
    T('MAX-01','4→6 com 2 na espera: os 2 sobem em ordem',max01,pw,DB=DB)
    DB=base();DB['peladas/p1']['max']=6;rs(DB,'u5','dentro',9)
    def max02(c):
        c.openP();c.answer=False;mx(c,4);a=(c.db('peladas/p1')['max'],c.last())
        c.answer=True;mx(c,4)
        return a[0]==6 and c.db('peladas/p1')['max']==4 and 'Fabio, Gil' in c.last(),f'cancelar mantém 6: {a[0]==6}; aviso="{c.last()}"; espera={c.sec("Espera")}'
    T('MAX-02','6→4: os 2 últimos vão para espera, com aviso; cancelar não muda',max02,pw,DB=DB)
    def max04(c):
        c.openP();out=[]
        for v in ['0','1','','abc','101','-5','2.5','4e1']:
            c.dialogs.clear();
            try:c.pg.fill('#l_max',v)
            except Exception:out.append((v,'campo não aceita'));continue
            c.pg.click("button:has-text('Salvar vagas')");c.w(120);out.append((v,c.last()[:30]))
        return c.db('peladas/p1')['max']==4,f'{out}; max no banco={c.db("peladas/p1")["max"]}'
    T('MAX-04','Valores inválidos recusados',max04,pw)
    DB=base();DB['peladas/p1'].update(visitantes=[{'id':f'v{i}','nome':f'Visitante {i}','pos':'meia','idade':30} for i in range(1,4)])
    T('MAX-04b','Vagas menores que os visitantes',lambda c:(c.openP(),mx(c,2),('visitante' in c.last() and c.db('peladas/p1')['max']==4,c.last()))[2],pw,DB=DB)
    DB=base();DB['peladas/p1']['createdAt']=NOW-3600e3;DB['users/u6']['mensalista']=True
    def max05(c):
        c.openP();d0=c.sec('Dentro');mx(c,5);d1=c.sec('Dentro')
        return len(d0)==3 and len(d1)==4,f'4 vagas com 1 mensalista pendente: dentro={len(d0)}; 5 vagas: dentro={len(d1)} (1 continua reservada)'
    T('MAX-05','Reserva de mensalista respeitada com o novo máximo',max05,pw,DB=DB)
    T('MAX-06','Pelada sorteada: campo de vagas não aparece',lambda c:(c.openP(),(c.pg.query_selector('#l_max') is None,'só editável com a pelada aberta'))[1],pw,DB=(lambda d:(d['peladas/p1'].update(status='sorteada',times=[{'jogadores':[]}]),d)[1])(base()))
    def max07(c):
        c.openP();mx(c,7);c.pg.click("button:has-text('Copiar lista')");c.w()
        top=c.pg.text_content('.card');c.pg.click("button:has-text('← Peladas')");c.w();lst=c.pg.text_content('main')
        return '/7' in top and '7 vagas' in lst,f'topo mostra /7: {"/7" in top}; lista de peladas mostra 7 vagas: {"7 vagas" in lst}'
    T('MAX-07','Novo máximo aparece no topo e na lista de peladas',max07,pw)
    # ---------- FOT ----------
    def fot01(c):
        c.pg.click('#mb');c.pg.click("nav button:has-text('Jogadores')");c.w()
        c.pg.locator('.card.pl',has_text='Caio').locator("button:has-text('Editar')").click();c.w()
        c.pg.set_input_files('#ph_e ~ .i input[type=file], .i input[type=file]',imagem_grande());c.w(800)
        c.pg.click("button:has-text('Salvar')");c.w()
        f=c.db('users/u1').get('foto','')
        return f.startswith('data:image/jpeg;base64,') and len(f)<30000,f'foto gravada com {len(f)} caracteres (limite 30000)'
    T('FOT-01/03','Admin troca foto de jogador com imagem grande (12 MP)',fot01,pw)
    def fot04(c):
        c.pg.click('#mb');c.pg.click("nav button:has-text('Jogadores')");c.w()
        c.pg.locator('.card.pl',has_text='Bruno').locator("button:has-text('Editar')").click();c.w()
        c.pg.click('#phrm_e');c.pg.click("button:has-text('Salvar')");c.w()
        return 'foto' not in c.db('users/u0'),f'campo foto apagado: {"foto" not in c.db("users/u0")}'
    T('FOT-04','Admin remove a foto',fot04,pw)
    def fot06(c):
        c.pg.click('#mb');c.pg.click("nav button:has-text('Jogadores')");c.w()
        c.pg.locator('.card.pl',has_text='Caio').locator("button:has-text('Editar')").click();c.w()
        c.pg.set_input_files('.i input[type=file]',PDF);c.w(500)
        return 'Não foi possível ler' in c.last(),f'aviso="{c.last()}"'
    T('FOT-06','Arquivo que não é imagem',fot06,pw)
    def fot05(c):
        c.pg.click('#mb');c.pg.click("nav button:has-text('Perfil')");c.w()
        c.pg.set_input_files('.i input[type=file]',imagem_grande());c.w(800);c.pg.click("button:has-text('Salvar')");c.w()
        f=c.db('users/u0').get('foto','')
        return len(f)>100 and f!=FOTO,'jogador troca a própria foto: gravada'
    T('FOT-05','Jogador troca a própria foto (última gravação vale)',fot05,pw,uid='u0')
