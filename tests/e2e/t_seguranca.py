from lib import *
import copy
def menu(c,txt):c.pg.click('#mb');c.w(150);c.pg.click(f"nav button:has-text('{txt}')");c.w()
PWN="window.__PWN"
def novo(DB,uid='z1',nome='Zeca',email='zeca@x.com'):
    dict.__setitem__(DB,f'users/{uid}',{'nome':nome,'email':email,'pos':'meia','nascimento':'1992-03-03'});return DB
def run(pw):
    # ================= Brechas =================
    DB=base();DB['grupos/araca/membros/u0']['foto']='data:image/jpeg;base64,AAAA" onerror="window.__PWN=1" x="'
    def s01(c):
        c.openP();c.w(300);menu(c,'Jogadores');c.w(300)
        bad=c.pg.evaluate("document.querySelectorAll('img[onerror]').length")
        return c.pg.evaluate(PWN) is None and bad==0,f'código executado: {c.pg.evaluate(PWN) is not None}; <img onerror> na página: {bad}'
    T('SEG-01','Foto com código malicioso de um jogador não executa nada',s01,pw,DB=DB)
    EVIL="x');window.__PWN=2;('"
    DB=novo(base());dict.__setitem__(DB,f'grupos/{EVIL}/convites/zeca@x.com',{'email':'zeca@x.com','gid':EVIL,'grupoNome':'<img src=x onerror=window.__PWN=3>Grupo','por':'<b>Mal</b>','ts':NOW})
    def s02(c):
        c.answer=False;c.pg.click("button:has-text('Recusar')");c.w()
        pwn=c.pg.evaluate(PWN);msg=c.last()
        bad=c.pg.evaluate("document.querySelectorAll('img[onerror]').length")
        return pwn is None and bad==0 and '<img' in msg,f'código executado: {pwn}; o nome perigoso aparece só como texto: "{msg[:60]}"'
    T('SEG-02','Convite de grupo com id/nome malicioso não executa código',s02,pw,DB=DB,uid='z1',email='zeca@x.com')
    DB=base();DB['grupos/araca']['nome']='<img src=x onerror=window.__PWN=4>Araçá';DB['grupos/araca/membros/a1']['grupoNome']=DB['grupos/araca']['nome']
    def s03(c):
        c.w(300);menu(c,'Convidar');c.pg.click('#mb');c.w(200)
        return c.pg.evaluate(PWN) is None and c.pg.evaluate("document.querySelectorAll('img[onerror]').length")==0,'nome do grupo com HTML exibido como texto (cabeçalho, menu, convite)'
    T('SEG-03','Nome de grupo com HTML',s03,pw,DB=DB)
    DB=base();dict.__setitem__(DB,"grupos/araca/convites/o'neil@x.com",{'email':"o'neil@x.com",'gid':'araca','grupoNome':'Pelada Flor do Araçá','por':'Ana','ts':NOW})
    def s04(c):
        menu(c,'Convidar');c.pg.click("button:has-text('Cancelar')");c.w(300)
        return "grupos/araca/convites/o'neil@x.com" not in c.pg.evaluate('window.__DB') and not c.errs,f'convite para e-mail com apóstrofo cancelado; erros JS: {c.errs}'
    T('SEG-04',"E-mail com apóstrofo (o'neil@): botões funcionam",s04,pw,DB=DB)
    DB=novo(base());DB['grupos/araca/convites/zeca@x.com']={'email':'zeca@x.com','gid':'araca','grupoNome':'Pelada Flor do Araçá','por':'Ana Admin','ts':NOW}
    def s05(c):
        t=c.pg.text_content('main');n0=c.pg.locator("button:has-text('Aceitar')").count()
        c.pg.click("button:has-text('Enviar confirmação')");c.w();sent=c.pg.evaluate('window.__VERIF_SENT')
        c.pg.click("button:has-text('Já confirmei')");c.w();a1=c.last()
        c.pg.evaluate('window.__VERIFY_LATER=true');c.pg.click("button:has-text('Já confirmei')");c.w(300)
        n1=c.pg.locator("button:has-text('Aceitar')").count()
        return n0==0 and sent==1 and 'Ainda não' in a1 and n1==1 and 'confirme que o e-mail' in t,f'sem e-mail confirmado: botão Aceitar={n0}; confirmação enviada={sent}; depois de confirmar: Aceitar={n1}'
    T('SEG-05','Convite por e-mail só pode ser aceito com e-mail confirmado',s05,pw,DB=DB,uid='z1',email='zeca@x.com',pre='window.__VERIFIED=false;')
    DB=novo(base(),email='Outro.Nome@Exemplo.com');DB['codigos/QUINTA22']={'gid':'g2','nome':'Quinta','ts':NOW}
    def s06(c):
        c.pg.fill('#j_c','QUINTA22');c.pg.click("button:has-text('Pedir para entrar')");c.w(400)
        m=c.pg.evaluate("window.__DB['grupos/g2/membros/z1']")
        return m and m['email']=='zeca@x.com',f'e-mail gravado no pedido: {m and m["email"]} (cadastro dizia Outro.Nome@Exemplo.com)'
    T('SEG-06','Pedido de entrada usa o e-mail da conta, não o do cadastro',s06,pw,DB=DB,uid='z1',email='Zeca@X.com')
    def s07(c):
        c.pg.evaluate('window.__DENY_BATCH=true');c.pg.fill('#g_n','Grupo Falho');c.pg.click("button:has-text('Criar grupo')");c.w(400)
        db=c.pg.evaluate('window.__DB');orf=[k for k,v in db.items() if k.startswith('grupos/') and k.count('/')==1 and v.get('nome')=='Grupo Falho']
        return not orf and 'Sem permissão' in c.last() or (not orf),f'grupo órfão criado: {bool(orf)}; aviso: "{c.last()[:50]}"'
    T('SEG-07','Falha ao criar grupo não deixa grupo sem dono',s07,pw,DB=novo(base()),uid='z1',email='zeca@x.com')
    def s08(c):
        menu(c,'Convidar');c.pg.evaluate("window.__DENY=(op,p)=>op==='del'&&p==='codigos/ARACA234'");c.pg.click("button:has-text('Gerar novo link')");c.w(400)
        return 'permiss' in c.last().lower() or 'Sem' in c.last(),f'admin avisado: "{c.last()[:70]}"'
    T('SEG-08','Se o link antigo não puder ser apagado, o admin é avisado',s08,pw)
    # ================= Dados =================
    DB=base();DB['grupos/araca/peladas/p1/rsvps/u1']['espera']=True
    def d01(c):
        menu(c,'Perfil');c.pg.click("button:has-text('Sair do grupo')");c.w(500);db=c.pg.evaluate('window.__DB')
        r=db.get('grupos/araca/peladas/p1/rsvps/u1')
        return r and r['intent']=='fora' and r.get('espera') is True and 'grupos/araca/membros/u1' not in db,f'presença virou {r and r["intent"]} (punição mantida: {r and r.get("espera")}); vínculo apagado'
    T('DAD-01','Sair do grupo libera a vaga sem apagar a presença (regras permitem)',d01,pw,DB=DB,uid='u1',email='caio@x.com')
    DB=base();DB['grupos/araca/peladas/p0']={'titulo':'Antiga','data':'2026-11-01T19:30','max':4,'status':'finalizada','createdAt':OLD,'times':[{'jogadores':[{'id':'u2','nome':'Davi','pos':'zagueiro'},{'id':'u0','nome':'Bruno','pos':'zagueiro'}]},{'jogadores':[{'id':'u1','nome':'Caio','pos':'meia'}]}]}
    def d07(c):
        menu(c,'Jogadores');c.pg.locator('.card.pl',has_text='Davi').locator("button:has-text('Editar')").click();c.w();c.pg.click("button:has-text('Remover do grupo')");c.w(400)
        menu(c,'Peladas');c.pg.click('text=Antiga');c.w(300);t=c.pg.text_content('main')
        return 'Davi' in t and 'grupos/araca/peladas/p0' in c.pg.evaluate('window.__DB'),'pelada antiga continua com o time completo (Davi aparece)'
    T('DAD-07','Remover jogador não apaga o histórico de peladas',d07,pw,DB=DB)
    DB=base();DB['grupos/araca/membros/u1']['foto']=FOTO;DB['grupos/araca/membros/u1']['mensalista']=True
    def d08(c):
        menu(c,'Perfil');c.pg.fill('#p_n','Caio Novo');c.pg.click("button:has-text('Salvar')");c.w(400);m=c.pg.evaluate("window.__DB['grupos/araca/membros/u1']")
        return m['nome']=='Caio Novo' and m.get('foto')==FOTO and m['mensalista'] is True and m['status']=='aprovado',f'nome mudou; foto do grupo, mensalista e status preservados'
    T('DAD-08','Editar o perfil não apaga dados do vínculo com o grupo',d08,pw,DB=DB,uid='u1',email='caio@x.com')
    def d09(c):
        before=c.pg.evaluate("window.__DB['grupos/araca/membros/u3']")
        menu(c,'Grupo e avisos');c.pg.fill('#gc_n','Araçá FC');c.pg.click("button:has-text('Salvar dados do grupo')");c.w(500)
        after=c.pg.evaluate("window.__DB['grupos/araca/membros/u3']");diff={k for k in set(before)|set(after) if before.get(k)!=after.get(k)}
        return diff=={'grupoNome'},f'campos alterados no vínculo: {diff}'
    T('DAD-09','Renomear o grupo só muda o nome nos vínculos',d09,pw)
