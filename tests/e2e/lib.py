"""Ambiente dos testes de tela: serve o app a partir da raiz do repositório e troca o
Firebase (gstatic) por um simulador em memória (pasta fake/). Sem rede e sem contas reais."""
import json,time,os,copy,traceback
from playwright.sync_api import sync_playwright
AQUI=os.path.dirname(os.path.abspath(__file__))
RAIZ=os.path.abspath(os.path.join(AQUI,'..','..'))
FAKE=os.path.join(AQUI,'fake');FIX=os.path.join(AQUI,'fixtures');OUT=os.path.join(AQUI,'saida')
os.makedirs(OUT,exist_ok=True)
def imagem_grande():
    """Foto de 12 megapixels gerada na hora (não fica no repositório)."""
    p=os.path.join(OUT,'grande.jpg')
    if not os.path.exists(p):
        from PIL import Image
        Image.effect_noise((4000,3000),80).convert('RGB').save(p,quality=95)
    return p
PDF=os.path.join(FIX,'nao-e-imagem.pdf')
_BROWSER=None
def navegador(pw):
    """Um Chrome por arquivo de teste; cada teste abre um contexto limpo (sem dados de outro teste)."""
    global _BROWSER
    if _BROWSER is None:
        exe=os.environ.get('CHROME_PATH')
        _BROWSER=pw.chromium.launch(**({'executable_path':exe} if exe else {}),args=['--no-sandbox'])
    return _BROWSER
def fechar_navegador():
    global _BROWSER
    if _BROWSER:_BROWSER.close();_BROWSER=None
NOW=int(time.time()*1000);OLD=NOW-3*86400e3
FOTO='data:image/jpeg;base64,'+open(os.path.join(FIX,'foto.b64')).read().strip()
GID='araca'
def _mem(id,u,status='aprovado'):
    m={k:v for k,v in u.items() if k in ('nome','email','pos','nascimento','foto','idade')}
    m.update(uid=id,gid=GID,grupoNome='Pelada Flor do Araçá',status=u.get('status',status),admin=u.get('admin',False),mensalista=u.get('mensalista',False))
    return m
def seed(max_=4,created=OLD,status='aberta',vis=None,mens=()):
    DB=ADB()
    users={'a1':{'nome':'Ana Admin','email':'adm@x.com','admin':True,'status':'aprovado','pos':'meia','nascimento':'1990-05-10','mensalista':False}}
    for i,n in enumerate(['Bruno','Caio','Davi','Edu','Fabio','Gil','Hugo']):
        users[f'u{i}']={'nome':n,'email':f'{n.lower()}@x.com','admin':False,'status':'aprovado','pos':'zagueiro','nascimento':'1995-01-01','mensalista':n in mens,**({'foto':FOTO} if n=='Bruno' else {})}
    users['pend']={'nome':'Pendente','status':'pendente','admin':False,'mensalista':False,'pos':'meia','email':'p@x.com','nascimento':'1995-01-01'}
    DB['grupos/araca']={'nome':'Pelada Flor do Araçá','criadoPor':'a1','criadoEm':OLD,'vagasPadrao':20,'localPadrao':'https://maps.app.goo.gl/GMAQRhsgS6eGXB4j8','codigo':'ARACA234'}
    DB['codigos/ARACA234']={'gid':'araca','nome':'Pelada Flor do Araçá','ts':OLD}
    for id,u in users.items():
        DB[f'users/{id}']={k:v for k,v in u.items() if k in ('nome','email','pos','nascimento','foto')}
        DB[f'grupos/araca/membros/{id}']=_mem(id,u)
    DB['grupos/araca/peladas/p1']={'titulo':'Pelada Teste','data':'2026-12-20T19:30','max':max_,'status':status,'createdAt':created,'local':'',**({'visitantes':vis} if vis else {})}
    return DB
def rs(DB,u,intent,dt,esp=False,pre=False):
    DB[f'grupos/araca/peladas/p1/rsvps/{u}']={'intent':intent,'ts':OLD+dt*1000,'by':u,**({'espera':True} if esp else {}),**({'pre':True} if pre else {})}
class ADB(dict):
    """Permite que os testes antigos usem 'peladas/..' e 'users/..' no modelo de grupos."""
    def _k(s,k):
        if k.startswith('peladas/'):return 'grupos/araca/'+k
        if k.startswith('users/') and 'grupos/araca/membros/'+k[6:] in s:return 'grupos/araca/membros/'+k[6:]
        return k
    def __getitem__(s,k):return dict.__getitem__(s,s._k(k))
    def __setitem__(s,k,v):dict.__setitem__(s,s._k(k),v)
def base():
    DB=seed()
    for k,u in enumerate(['u0','u1','u2','u3','u4']):rs(DB,u,'dentro',k+1)
    rs(DB,'u5','fora',6)
    return DB
def fixdb(DB):
    """Testes antigos ajustam DB['peladas/p1'] e DB['users/x']: leva para o modelo de grupos."""
    out={}
    for k,v in DB.items():
        if k.startswith('peladas/'):k='grupos/araca/'+k
        out[k]=v
    for k in list(out):
        if k.startswith('users/'):
            id=k.split('/')[1];m=out.get(f'grupos/araca/membros/{id}')
            if m is not None:
                for f in ('nome','foto','mensalista','nascimento','idade'):
                    if f in v and False:pass
    return out
RES=[]
ACC={'adm@x.com':{'uid':'a1','pw':'123456'},'bruno@x.com':{'uid':'u0','pw':'123456'},'caio@x.com':{'uid':'u1','pw':'123456'},
     'davi@x.com':{'uid':'u2','pw':'123456'},'p@x.com':{'uid':'pend','pw':'123456'},'inat@x.com':{'uid':'inat','pw':'123456'}}
def M(id,desc,why,tipo='MANUAL'):
    """Caso que não roda aqui: MANUAL (celular, e-mail ou Firebase real) ou REGRAS (coberto pelo job do emulador)."""
    RES.append((id,tipo,desc,why));print(id,tipo,'-',why)
class Ctx:
    def __init__(s,pw,DB,uid='a1',w=390,h=844,dark=False,email=None,url='http://t/index.html',pre='',acc=None):
        s.b=navegador(pw).new_context(viewport={'width':w,'height':h},color_scheme='dark' if dark else 'light')
        s.pg=pg=s.b.new_page()
        pg.add_init_script(pre+"window.__ACC=%s;"%json.dumps(acc or ACC)+"window.__EMAIL=%s;"%json.dumps(email)+"window.__UID=%s;window.__DB=%s;window.__W=[];window.__CLIP=null;Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>{window.__CLIP=t}}});"%(json.dumps(uid),json.dumps(DB)))
        s.errs=[];pg.on('pageerror',lambda e:s.errs.append(str(e)))
        s.dialogs=[];s.answer=True
        pg.on('dialog',lambda d:(s.dialogs.append(d.message),d.accept() if s.answer else d.dismiss()))
        fake={'firebase-app.js':'app','firebase-auth.js':'auth','firebase-firestore.js':'fs'}
        pg.route('https://www.gstatic.com/**',lambda r:r.fulfill(path=os.path.join(FAKE,fake[r.request.url.split('/')[-1]]+'.js'),content_type='text/javascript'))
        def srv(r):
            f=os.path.join(RAIZ,(r.request.url.split('http://t/')[1].split('?')[0] or 'index.html'))
            r.fulfill(path=f) if os.path.exists(f) else r.fulfill(status=404,body='')
        pg.route('http://t/**',srv)
        pg.route('https://accounts.google.com/**',lambda r:r.abort())
        pg.route('https://fonts.googleapis.com/**',lambda r:r.abort())
        pg.goto(url);pg.wait_for_timeout(500)
    def w(s,ms=250):s.pg.wait_for_timeout(ms)
    def openP(s):s.pg.click('text=Pelada Teste');s.w()
    def secs(s):return s.pg.eval_on_selector_all('.sec h4','e=>e.map(x=>x.textContent.trim())')
    def sec(s,title):
        return s.pg.evaluate("t=>{const h=[...document.querySelectorAll('.sec h4')].find(x=>x.textContent.includes(t));return h?[...h.parentElement.querySelectorAll('.pl .i')].map(x=>x.textContent.trim()):null}",title)
    def row(s,n):return s.pg.locator('.sec .pl',has_text=n).first
    def db(s,k):
        if k.startswith('peladas/'):k='grupos/araca/'+k
        elif k.startswith('users/'):k='grupos/araca/membros/'+k.split('/')[1]
        return s.pg.evaluate(f"window.__DB[{json.dumps(k)}]")
    def last(s):return s.dialogs[-1] if s.dialogs else ''
    def close(s):s.b.close()
def T(id,desc,fn,pw,**kw):
    c=None
    try:
        c=Ctx(pw,dict(kw.pop('DB',None) or base()),**kw)
        ok,obs=fn(c)
        if c.errs:ok,obs=False,obs+' | ERRO JS: '+'; '.join(c.errs)
        if not ok:
            try:c.pg.screenshot(path=os.path.join(OUT,id.replace('/','_')+'.png'),full_page=True)
            except Exception:pass
    except Exception as e:
        ok,obs=False,'EXCEÇÃO: '+str(e).split('\n')[0][:200]
        try:c and c.pg.screenshot(path=os.path.join(OUT,id.replace('/','_')+'.png'),full_page=True)
        except Exception:pass
    finally:
        if c:c.close()
    RES.append((id,'PASSOU' if ok else 'FALHOU',desc,obs));print(id,'PASSOU' if ok else 'FALHOU','-',obs)
