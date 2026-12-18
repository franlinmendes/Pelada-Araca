// Testes das regras do Firestore (firestore.rules) no emulador local.
// Rodar: npm install  e depois  npm run test:regras
import { initializeTestEnvironment, assertFails, assertSucceeds } from '@firebase/rules-unit-testing';
import { doc, getDoc, setDoc, updateDoc, deleteDoc, collection, getDocs, query, where, collectionGroup, writeBatch } from 'firebase/firestore';
import { readFileSync } from 'node:fs';
import { test, before, after, beforeEach } from 'node:test';

const AGORA = Date.now();
let env;

before(async () => {
  env = await initializeTestEnvironment({
    projectId: 'pelada-raiz-test',
    firestore: { rules: readFileSync('firestore.rules', 'utf8'), host: '127.0.0.1', port: 8080 },
  });
});
after(() => env.cleanup());

// Grupo A: aA admin, jA jogador, pA pendente, iA negado (inativo). Grupo B: aB admin.
const membro = (uid, gid, extra = {}) => ({ uid, gid, nome: uid, email: uid + '@x.com', status: 'aprovado', admin: false, mensalista: false, ...extra });
beforeEach(async () => {
  await env.clearFirestore();
  await env.withSecurityRulesDisabled(async (ctx) => {
    const db = ctx.firestore();
    const put = (p, d) => setDoc(doc(db, p), d);
    await put('grupos/A', { nome: 'Grupo A', criadoPor: 'aA', criadoEm: AGORA - 864e5, codigo: 'CODA' });
    await put('grupos/B', { nome: 'Grupo B', criadoPor: 'aB', criadoEm: AGORA - 864e5 });
    await put('codigos/CODA', { gid: 'A', nome: 'Grupo A', ts: AGORA });
    await put('grupos/A/membros/aA', membro('aA', 'A', { admin: true }));
    await put('grupos/A/membros/jA', membro('jA', 'A'));
    await put('grupos/A/membros/pA', membro('pA', 'A', { status: 'pendente' }));
    await put('grupos/A/membros/iA', membro('iA', 'A', { status: 'inativo' }));
    await put('grupos/B/membros/aB', membro('aB', 'B', { admin: true }));
    await put('grupos/A/ratings/jA', { nota: 7, vel: 6 });
    await put('grupos/A/peladas/p1', { titulo: 'P1', status: 'aberta', max: 10, participantes: ['aA', 'jA'], votacaoAte: AGORA + 864e5 });
    await put('grupos/A/peladas/p2', { titulo: 'P2', status: 'finalizada', max: 10, participantes: ['aA', 'jA'], votacaoAte: AGORA + 864e5 });
    await put('users/jA', { nome: 'jA', email: 'ja@x.com' });
  });
});

const db = (uid, email, verificado = true) => (uid
  ? env.authenticatedContext(uid, { email: email || uid.toLowerCase() + '@x.com', email_verified: verificado })
  : env.unauthenticatedContext()).firestore();
const FOTO = 'data:image/jpeg;base64,/9j/AAAA';

// ---------------- Negados ----------------
test('SEC-N01 anônimo não lê nada', async () => {
  await assertFails(getDoc(doc(db(null), 'grupos/A')));
  await assertFails(getDoc(doc(db(null), 'grupos/A/peladas/p1')));
});
test('SEC-N02 logado sem grupo não lê o grupo', async () => {
  await assertFails(getDocs(collection(db('zz'), 'grupos/A/membros')));
  await assertFails(getDoc(doc(db('zz'), 'grupos/A/peladas/p1')));
});
test('SEC-N03 membro do grupo A não lê o grupo B', async () => {
  await assertFails(getDoc(doc(db('jA'), 'grupos/B')));
  await assertFails(getDocs(collection(db('aA'), 'grupos/B/membros')));
});
test('SEC-N04 admin do grupo A não grava no grupo B', async () => {
  await assertFails(setDoc(doc(db('aA'), 'grupos/B/peladas/x'), { titulo: 'x' }));
  await assertFails(updateDoc(doc(db('aA'), 'grupos/B/membros/aB'), { admin: false }));
});
test('SEC-N05 pendente e negado não leem peladas nem membros', async () => {
  for (const u of ['pA', 'iA']) {
    await assertFails(getDoc(doc(db(u), 'grupos/A/peladas/p1')));
    await assertFails(getDocs(collection(db(u), 'grupos/A/membros')));
  }
});
test('SEC-N06 entrar sozinho como aprovado, admin ou mensalista é recusado', async () => {
  const d = db('zz');
  await assertFails(setDoc(doc(d, 'grupos/A/membros/zz'), membro('zz', 'A', { status: 'aprovado' })));
  await assertFails(setDoc(doc(d, 'grupos/A/membros/zz'), membro('zz', 'A', { status: 'pendente', admin: true, codigo: 'CODA' })));
  await assertFails(setDoc(doc(d, 'grupos/A/membros/zz'), membro('zz', 'A', { status: 'pendente', mensalista: true, codigo: 'CODA' })));
  await assertFails(setDoc(doc(d, 'grupos/A/membros/zz'), membro('zz', 'A', { status: 'pendente', codigo: 'ERRADO' })));
});
test('SEC-N07 criar grupo em nome de outra pessoa', async () => {
  await assertFails(setDoc(doc(db('zz'), 'grupos/C'), { nome: 'C', criadoPor: 'outro', criadoEm: Date.now() }));
});
test('SEC-N08 criador removido não volta como admin depois do primeiro minuto', async () => {
  await env.withSecurityRulesDisabled((c) => deleteDoc(doc(c.firestore(), 'grupos/B/membros/aB')));
  await assertFails(setDoc(doc(db('aB'), 'grupos/B/membros/aB'), membro('aB', 'B', { admin: true })));
});
test('SEC-N09 jogador não muda status, admin, mensalista nem o vínculo de outro', async () => {
  const d = db('jA');
  await assertFails(updateDoc(doc(d, 'grupos/A/membros/jA'), { admin: true }));
  await assertFails(updateDoc(doc(d, 'grupos/A/membros/jA'), { mensalista: true }));
  await assertFails(updateDoc(doc(db('pA'), 'grupos/A/membros/pA'), { status: 'aprovado' }));
  await assertFails(updateDoc(doc(d, 'grupos/A/membros/aA'), { nome: 'x' }));
});
test('SEC-N10 jogador não lê notas, decisões, relatos, avisos e convites', async () => {
  const d = db('jA');
  await assertFails(getDoc(doc(d, 'grupos/A/ratings/jA')));
  await assertFails(getDocs(collection(d, 'grupos/A/problemas')));
  await assertFails(getDoc(doc(d, 'grupos/A/config/contatos')));
  await assertFails(getDocs(collection(d, 'grupos/A/convites')));
  await assertFails(getDocs(collection(d, 'grupos/A/peladas/p2/decisoes')));
});
test('SEC-N11 votos: em nome de outro, em si mesmo, fora da lista', async () => {
  const d = db('jA');
  await assertFails(setDoc(doc(d, 'grupos/A/peladas/p2/votos/aA'), { notas: { jA: 8 } }));
  await assertFails(setDoc(doc(d, 'grupos/A/peladas/p2/votos/jA'), { notas: { jA: 8 } }));
  await assertFails(setDoc(doc(d, 'grupos/A/peladas/p2/votos/jA'), { notas: { zz: 8 } }));
});
test('SEC-N12 presença: prioridade, horário falso, tirar a punição', async () => {
  const d = db('jA'), p = 'grupos/A/peladas/p1/rsvps/jA';
  await assertFails(setDoc(doc(d, p), { intent: 'dentro', ts: Date.now(), by: 'jA', pre: true }));
  await assertFails(setDoc(doc(d, p), { intent: 'dentro', ts: Date.now() - 3600e3, by: 'jA' }));
  await env.withSecurityRulesDisabled((c) => setDoc(doc(c.firestore(), p), { intent: 'dentro', ts: AGORA, by: 'aA', espera: true }));
  await assertFails(setDoc(doc(d, p), { intent: 'dentro', ts: Date.now(), by: 'jA' }));
});
test('SEC-N13 códigos: listar e criar sem ser admin', async () => {
  await assertFails(getDocs(collection(db('jA'), 'codigos')));
  await assertFails(setDoc(doc(db('jA'), 'codigos/NOVO'), { gid: 'A', nome: 'A', ts: 1 }));
});
test('SEC-N14 foto grande demais', async () => {
  await assertFails(updateDoc(doc(db('jA'), 'grupos/A/membros/jA'), { foto: 'x'.repeat(31000) }));
});
test('SEC-N15 admin não tira o próprio acesso nem se remove', async () => {
  await assertFails(updateDoc(doc(db('aA'), 'grupos/A/membros/aA'), { admin: false }));
  await assertFails(deleteDoc(doc(db('aA'), 'grupos/A/membros/aA')));
});
test('SEC-N16 cadastro de outra pessoa no app', async () => {
  await assertFails(getDoc(doc(db('aA'), 'users/jA')));
  await assertFails(updateDoc(doc(db('aA'), 'users/jA'), { nome: 'x' }));
});
test('SEC-N17 convite por e-mail de outra pessoa', async () => {
  await env.withSecurityRulesDisabled((c) => setDoc(doc(c.firestore(), 'grupos/A/convites/outro@x.com'), { email: 'outro@x.com', gid: 'A' }));
  await assertFails(setDoc(doc(db('zz', 'zz@x.com'), 'grupos/A/membros/zz'), membro('zz', 'A')));
  await assertFails(getDoc(doc(db('zz', 'zz@x.com'), 'grupos/A/convites/outro@x.com')));
});

// ---------------- Permitidos ----------------
test('SEC-OK01 admin aprova, promove, marca mensalista, troca foto e remove', async () => {
  const d = db('aA');
  await assertSucceeds(updateDoc(doc(d, 'grupos/A/membros/pA'), { status: 'aprovado' }));
  await assertSucceeds(updateDoc(doc(d, 'grupos/A/membros/jA'), { admin: true, mensalista: true, foto: 'data:image/jpeg;base64,AA' }));
  await assertSucceeds(deleteDoc(doc(d, 'grupos/A/membros/iA')));
});
test('SEC-OK02 jogador confirma a própria presença', async () => {
  await assertSucceeds(setDoc(doc(db('jA'), 'grupos/A/peladas/p1/rsvps/jA'), { intent: 'dentro', ts: Date.now(), by: 'jA' }));
});
test('SEC-OK03 criar grupo e virar o primeiro admin', async () => {
  const d = db('zz');
  await assertSucceeds(setDoc(doc(d, 'grupos/C'), { nome: 'Grupo C', criadoPor: 'zz', criadoEm: Date.now(), vagasPadrao: 20, localPadrao: '' }));
  await assertSucceeds(setDoc(doc(d, 'grupos/C/membros/zz'), membro('zz', 'C', { admin: true })));
  // Código no mesmo formato do app (8 letras/números); a regra exige 6 a 12.
  await assertSucceeds(setDoc(doc(d, 'codigos/CODIGOCC'), { gid: 'C', nome: 'Grupo C', ts: 1 }));
});
test('SEC-OK04 pedir entrada pelo código e listar os próprios vínculos', async () => {
  const d = db('zz');
  await assertSucceeds(getDoc(doc(d, 'codigos/CODA')));
  await assertSucceeds(setDoc(doc(d, 'grupos/A/membros/zz'), membro('zz', 'A', { status: 'pendente', codigo: 'CODA', email: 'zz@x.com' })));
  await assertSucceeds(getDocs(query(collectionGroup(d, 'membros'), where('uid', '==', 'zz'))));
});
test('SEC-OK05 convidado por e-mail aceita e entra aprovado', async () => {
  await assertSucceeds(setDoc(doc(db('aA'), 'grupos/A/convites/zz@x.com'), { email: 'zz@x.com', gid: 'A', grupoNome: 'Grupo A', por: 'aA', ts: 1 }));
  const d = db('zz', 'ZZ@x.com');
  await assertSucceeds(getDocs(query(collectionGroup(d, 'convites'), where('email', '==', 'zz@x.com'))));
  await assertSucceeds(setDoc(doc(d, 'grupos/A/membros/zz'), membro('zz', 'A')));
  await assertSucceeds(deleteDoc(doc(d, 'grupos/A/convites/zz@x.com')));
});
test('SEC-OK06 jogador sai do grupo e edita o próprio perfil', async () => {
  await assertSucceeds(updateDoc(doc(db('jA'), 'grupos/A/membros/jA'), { nome: 'Novo nome' }));
  await assertSucceeds(updateDoc(doc(db('jA'), 'users/jA'), { nome: 'Novo nome' }));
  await assertSucceeds(deleteDoc(doc(db('jA'), 'grupos/A/membros/jA')));
});
test('SEC-OK07 jogador vota dentro do prazo', async () => {
  await assertSucceeds(setDoc(doc(db('jA'), 'grupos/A/peladas/p2/votos/jA'), { notas: { aA: 8 }, ts: Date.now() }));
});

// ---------------- Achados da auditoria de segurança ----------------
test('SEC-N18 foto com código (aspas, javascript) é recusada; foto antiga não trava outras edições', async () => {
  await assertFails(updateDoc(doc(db('jA'), 'grupos/A/membros/jA'), { foto: 'data:image/jpeg;base64,AA" onerror="x' }));
  await assertFails(updateDoc(doc(db('jA'), 'users/jA'), { foto: 'javascript:alert(1)' }));
  await assertSucceeds(updateDoc(doc(db('jA'), 'grupos/A/membros/jA'), { foto: FOTO }));
  await env.withSecurityRulesDisabled((c) => updateDoc(doc(c.firestore(), 'users/jA'), { foto: 'formato-antigo' }));
  await assertSucceeds(updateDoc(doc(db('jA'), 'users/jA'), { nome: 'Outro nome' }));
});
test('SEC-N19 ninguém grava e-mail de outra pessoa no próprio cadastro ou pedido', async () => {
  await assertFails(setDoc(doc(db('zz'), 'grupos/A/membros/zz'), membro('zz', 'A', { status: 'pendente', codigo: 'CODA', email: 'chefe@x.com' })));
  await assertFails(updateDoc(doc(db('jA'), 'grupos/A/membros/jA'), { email: 'chefe@x.com' }));
  await assertFails(setDoc(doc(db('zz'), 'users/zz'), { nome: 'zz', email: 'chefe@x.com' }));
});
test('SEC-N20 convite por e-mail não pode ser aceito sem e-mail confirmado', async () => {
  await env.withSecurityRulesDisabled((c) => setDoc(doc(c.firestore(), 'grupos/A/convites/zz@x.com'), { email: 'zz@x.com', gid: 'A' }));
  await assertFails(setDoc(doc(db('zz', 'zz@x.com', false), 'grupos/A/membros/zz'), membro('zz', 'A', { email: 'zz@x.com' })));
  await assertSucceeds(setDoc(doc(db('zz', 'zz@x.com', true), 'grupos/A/membros/zz'), membro('zz', 'A', { email: 'zz@x.com' })));
});
test('SEC-N21 outro admin não remove nem rebaixa quem criou o grupo', async () => {
  await env.withSecurityRulesDisabled((c) => setDoc(doc(c.firestore(), 'grupos/A/membros/a2'), membro('a2', 'A', { admin: true })));
  await assertFails(updateDoc(doc(db('a2'), 'grupos/A/membros/aA'), { admin: false }));
  await assertFails(deleteDoc(doc(db('a2'), 'grupos/A/membros/aA')));
  await assertSucceeds(updateDoc(doc(db('aA'), 'grupos/A/membros/a2'), { admin: false }));
});
test('SEC-N22 quem foi negado não apaga a negativa para pedir de novo', async () => {
  await assertFails(deleteDoc(doc(db('iA'), 'grupos/A/membros/iA')));
  await assertSucceeds(deleteDoc(doc(db('pA'), 'grupos/A/membros/pA')));
});
test('SEC-N23 ids perigosos: grupo e código fora do formato', async () => {
  await assertFails(setDoc(doc(db('zz'), "grupos/x');alert(1);('"), { nome: 'Mal', criadoPor: 'zz', criadoEm: Date.now() }));
  await assertFails(setDoc(doc(db('aA'), 'codigos/abc<b>'), { gid: 'A', nome: 'A', ts: 1 }));
  await assertFails(setDoc(doc(db('aA'), 'grupos/A/convites/<b>@x.com'), { email: '<b>@x.com', gid: 'A' }));
});
test('SEC-N24 legado: congelado depois que a migração começa; cadastros novos ficam fora', async () => {
  await env.withSecurityRulesDisabled(async (c) => {
    const d = c.firestore();
    await setDoc(doc(d, 'users/aA'), { nome: 'aA', status: 'aprovado', admin: true });
    await setDoc(doc(d, 'users/velho'), { nome: 'velho', status: 'aprovado', admin: false, mensalista: false });
    await setDoc(doc(d, 'peladas/v1'), { titulo: 'antiga', status: 'aberta' });
  });
  // grupos/araca ainda não existe: o app antigo funciona
  await assertSucceeds(setDoc(doc(db('velho'), 'peladas/v1/rsvps/velho'), { intent: 'dentro', ts: Date.now(), by: 'velho' }));
  await assertFails(getDoc(doc(db('velho'), 'users/jA')));  // cadastro novo (sem status) não aparece para o legado
  await assertSucceeds(getDocs(collection(db('velho'), 'users')));  // o app antigo lista os jogadores
  await env.withSecurityRulesDisabled((c) => setDoc(doc(c.firestore(), 'grupos/araca'), { nome: 'Pelada Flor do Araçá', criadoPor: 'aA', criadoEm: AGORA }));
  await assertFails(setDoc(doc(db('velho'), 'peladas/v1/rsvps/velho'), { intent: 'fora', ts: Date.now(), by: 'velho' }));
  await assertFails(updateDoc(doc(db('aA'), 'peladas/v1'), { titulo: 'x' }));
  await assertSucceeds(getDoc(doc(db('aA'), 'peladas/v1')));  // a migração ainda consegue ler
  await assertSucceeds(getDocs(collection(db('aA'), 'users')));  // a migração e o backup ainda listam
  await assertFails(getDocs(collection(db('velho'), 'users')));    // jogador do app antigo não lista mais
});
test('SEC-N25 admin não grava vínculo com uid ou gid trocado', async () => {
  await assertFails(setDoc(doc(db('aA'), "grupos/A/membros/x'y"), membro("x'y", 'A')));
  await assertFails(setDoc(doc(db('aA'), 'grupos/A/membros/novo'), membro('outro', 'A')));
  await assertFails(updateDoc(doc(db('aA'), 'grupos/A/membros/jA'), { gid: 'B' }));
});
test('SEC-OK08 grupo e primeiro admin no mesmo lote', async () => {
  const d = db('zz'), b = writeBatch(d);
  b.set(doc(d, 'grupos/D'), { nome: 'Grupo D', criadoPor: 'zz', criadoEm: Date.now(), vagasPadrao: 20, localPadrao: '' });
  b.set(doc(d, 'grupos/D/membros/zz'), membro('zz', 'D', { admin: true, email: 'zz@x.com' }));
  await assertSucceeds(b.commit());
});
