// Pelada Raiz: estado global do app.
// G é o grupo aberto, GR o documento do grupo, PROF o cadastro no app,
// MYG os vínculos do usuário com cada grupo, INV os convites por e-mail.
// ----------------------------------------------------------------------

let PRB = [], sentOk = false;
let NEWSEL = new Set(), REG = "", VN = {}, FB = {}, USER = void 0, ME = null, U = {}, UP = [], UI = [], mainUnsubs = [], R = {}, PL = [], RS = {}, VT = {}, DC = {}, VD = {}, CT = [], GRP = "";
let tab = "peladas", curP = null, editU = null, showNew = false, mode = "login", registering = false, usersLoaded = false;
let unsubs = [], rsUnsub = null, subAdmin = false;
// Grupos: G = grupo aberto; GR = documento do grupo; PROF = cadastro no app; MYG = meus vínculos (por grupo); INV = convites por e-mail para mim.
let PREV_ST = {};
let G = null, GR = null, PROF = null, MYG = {}, INV = [], CVE = [], profLoaded = false, mygLoaded = false, invLoaded = false, autoDone = false, joining = false;
const gp = () => ["grupos", G];
const myMem = () => G ? MYG[G] : null;
const gNome = () => GR && GR.nome || (myMem() || {}).grupoNome || "";
const isAdm = () => !!(ME && ME.admin);
