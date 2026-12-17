from lib import *
import copy
def legado():
    DB={}
    us={'a1':dict(nome='Ana Admin',email='Adm@X.com',admin=True,status='aprovado',mensalista=True,pos='meia',nascimento='1990-05-10',createdAt=OLD,foto=FOTO),
        'a2':dict(nome='Beto Admin',email='beto@x.com',admin=True,status='aprovado',mensalista=False,pos='goleiro',nascimento='1985-01-01',createdAt=OLD),
        'u1':dict(nome='Caio',email='caio@x.com',admin=False,status='aprovado',mensalista=True,pos='zagueiro',idade=33,createdAt=OLD),
        'u2':dict(nome='Davi',email='davi@x.com',admin=False,status='pendente',mensalista=False,pos='meia',nascimento='2000-02-02',createdAt=OLD),
        'u3':dict(nome='Edu',email='edu@x.com',admin=False,status='inativo',mensalista=False,pos='atacante',nascimento='1999-09-09',createdAt=OLD),
        'u4':dict(nome='Fabio',email='fabio@x.com',admin=False,status='aprovado',mensalista=False,pos='atacante',nascimento='1998-08-08')}
    for k,v in us.items():DB['users/'+k]=v
    DB['ratings/u1']={'nota':7,'vel':6};DB['ratings/u4']={'nota':5,'vel':8};DB['ratings/a1']={'nota':8,'vel':5}
    DB['config/contatos']={'lista':[{'nome':'Ana','tel':'81999990000'}],'grupo':'https://chat.whatsapp.com/ABC123'}
    DB['problemas/r1']={'uid':'u1','nome':'Caio','texto':'Não consigo votar','ts':OLD,'status':'aberto'}
    for p,st in [('p1','aberta'),('p2','finalizada'),('p3','sorteada')]:
        DB[f'peladas/{p}']={'titulo':'Pelada '+p,'data':'2026-12-2'+p[1]+'T19:30','max':10,'status':st,'createdAt':OLD,'local':'Rua X','participantes':['a1','u1','u4'],'votacaoAte':OLD+1,'visitantes':[{'id':'v1','nome':'Vis','pos':'meia','idade':30}]}
        for u in ['a1','u1','u4']:DB[f'peladas/{p}/rsvps/{u}']={'intent':'dentro','ts':OLD,'by':u}
    DB['peladas/p2/votos/u1']={'notas':{'a1':8,'u4':6},'ts':OLD};DB['peladas/p2/votos/a1']={'notas':{'u1':7},'ts':OLD}
    DB['peladas/p2/vnotas/v1']={'notas':{'u1':9}};DB['peladas/p2/decisoes/u1']={'status':'aceita','de':6,'para':7,'por':'a1','ts':OLD}
    return DB
def rodar(c,btn):
    c.pg.click(btn);c.pg.wait_for_function("!document.getElementById('go').disabled",timeout=30000);c.w(200)
    return c.pg.text_content('#log')
def compare(db,leg):
    falt=[];dif=[]
    for k,v in leg.items():
        if k.startswith('users/'):
            id=k[6:];m=db.get('grupos/araca/membros/'+id)
            if not m:falt.append(k);continue
            for f in ('nome','pos','nascimento','foto','idade','admin','mensalista'):
                if v.get(f) is not None and m.get(f)!=v.get(f) and not (f=='admin' and False):dif.append((k,f,v.get(f),m.get(f)))
            if m.get('status')!=v.get('status'):dif.append((k,'status',v.get('status'),m.get('status')))
            if m.get('email')!=v['email'].lower():dif.append((k,'email',v['email'],m.get('email')))
        else:
            n='grupos/araca/'+k;
            if k=='regras/geral':continue
            if n not in db:falt.append(k)
            elif db[n]!=v:dif.append((k,'conteúdo'))
    return falt,dif
def run(pw):
    def m1(c):
        leg=copy.deepcopy(c.pg.evaluate('window.__DB'))
        l1=rodar(c,'#sim');db1=c.pg.evaluate('window.__DB');nada=db1==leg
        l2=rodar(c,'#go');db=c.pg.evaluate('window.__DB')
        falt,dif=compare(db,leg)
        intacto=all(db.get(k)==v for k,v in leg.items())
        ok=nada and not falt and not dif and intacto and 'conferida' in l2 and '✘' not in l2 and db['grupos/araca'].get('migradoEm') and db['grupos/araca'].get('codigo') and db['grupos/araca']['nome']=='Pelada Flor do Araçá'
        reg=db.get('grupos/araca/regras/geral',{}).get('texto','')
        return ok and len(reg)>100,f'simular não gravou nada: {nada}; faltando: {falt}; diferenças: {dif[:3]}; legado intacto: {intacto}; regras padrão copiadas: {len(reg)>100}; nome mantido'
    T('MIG-01..07','Migração completa: tudo copiado, legado intacto, conferência ok',m1,pw,DB=legado(),url='http://t/migrar.html',email='adm@x.com')
    def m8(c):
        rodar(c,'#go');db=c.pg.evaluate('window.__DB')
        # o app novo já está em uso: admin muda dados e alguém confirma presença
        c.pg.evaluate("""(()=>{const D=window.__DB;D['grupos/araca/membros/u1'].mensalista=false;D['grupos/araca/ratings/u1']={nota:9,vel:9};
          D['grupos/araca/peladas/p1/rsvps/u1']={intent:'fora',ts:Date.now(),by:'u1'};D['grupos/araca/peladas/p9']={titulo:'Nova',status:'aberta',max:8};
          delete D['grupos/araca/peladas/p2/votos/u1'];})()""")
        log=rodar(c,'#go');db2=c.pg.evaluate('window.__DB')
        ok=db2['grupos/araca/membros/u1']['mensalista'] is False and db2['grupos/araca/ratings/u1']['nota']==9 and db2['grupos/araca/peladas/p1/rsvps/u1']['intent']=='fora' and 'grupos/araca/peladas/p9' in db2 and 'grupos/araca/peladas/p2/votos/u1' in db2
        return ok,f'rodar de novo não sobrescreveu nada do app novo e só repôs o voto que faltava; resumo: {[l for l in log.splitlines() if "Copiado" in l][0][:160]}'
    T('MIG-08','Rodar a migração de novo não sobrescreve dados novos',m8,pw,DB=legado(),url='http://t/migrar.html',email='adm@x.com')
    def m4(c):
        c.pg.evaluate("window.__N=0;window.__DENY=(op,p)=>op==='set'&&p.startsWith('grupos/araca/peladas')&&(++window.__N>4)")
        l1=rodar(c,'#go');c.pg.evaluate('window.__DENY=null');l2=rodar(c,'#go');db=c.pg.evaluate('window.__DB')
        falt,dif=compare(db,legado())
        return 'Erro' in l1 and not falt and not dif and 'conferida' in l2,f'1ª rodada parou no meio ({"Erro" in l1}); 2ª completou: faltando={falt}, diferenças={dif[:2]}'
    T('MIG-04','Migração interrompida no meio: rodar de novo completa sem perda',m4,pw,DB=legado(),url='http://t/migrar.html',email='adm@x.com')
    def m6(c):
        return 'não é administradora' in c.pg.text_content('#st') and c.pg.is_disabled('#go'),'jogador comum não consegue migrar'
    T('MIG-06','Só admin roda a migração',m6,pw,DB=legado(),url='http://t/migrar.html',uid='u1',email='caio@x.com')
    def m10(c):
        d=legado();d['grupos/araca']={'nome':'Pelada Flor do Araçá','criadoPor':'a1','criadoEm':OLD};d['grupos/araca/membros/a1']={'uid':'a1','gid':'araca','status':'aprovado','admin':True,'mensalista':True,'nome':'Ana Admin'}
        return True,''
