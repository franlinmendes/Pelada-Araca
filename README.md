# Pelada Raiz

App (PWA) para organizar peladas em grupos: presença com lista de espera, mensalistas, visitantes, sorteio equilibrado de times e votação de notas.

- Hospedagem estática (GitHub Pages). Sem build: os arquivos são servidos como estão.
- Dados e login: Firebase (Authentication + Firestore). A segurança está em `firestore.rules`.

## Estrutura

| Caminho | O que tem |
|---|---|
| `index.html` | Estrutura da página e ordem dos scripts |
| `css/app.css` | Estilos |
| `js/util.js` | Utilidades: texto, datas, filtro, fotos, local |
| `js/estado.js` | Estado global (grupo aberto, usuário, listas) |
| `js/dados.js` | Firebase: login, assinaturas, escolha de grupo |
| `js/render.js` | Qual tela mostrar e menu lateral |
| `js/grupos.js` | Tela "Meus grupos": criar, entrar, aceitar convite, sair |
| `js/convites.js` | Aba Convidar: link e convite por e-mail |
| `js/conta.js` | Login e cadastro |
| `js/peladas.js` | Peladas, vagas e lista de espera, lista única, copiar lista |
| `js/pelada-admin.js` | Ações do admin na pelada, sorteio, avisos |
| `js/votacao.js` | Votação de notas e apuração |
| `js/jogadores.js` | Aba Jogadores (admin) |
| `js/grupo-config.js` | Aba Grupo e avisos (admin) |
| `js/perfil.js`, `js/regras.js`, `js/problemas.js`, `js/ajuda.js` | Telas menores |
| `js/main.js` | Inicia o app |
| `balance.js` | Sorteio equilibrado dos times |
| `sw.js` | Service worker (troque o nome do cache a cada publicação) |
| `backup.html` | Backup em JSON (admin) |
| `migrar.html` | Migração do modelo antigo para grupos (uso único) |
| `firestore.rules`, `firestore.indexes.json` | Regras e índices do Firestore |
| `tests/regras.test.mjs` | Testes das regras no emulador (`npm run test:regras`) |
| `TESTES.md` | Roteiro de testes manuais |
| `PUBLICAR.md` | Passo a passo da publicação da Entrega B |

## Modelo de dados

- `users/{uid}`: cadastro no app (nome, nascimento, posição, foto, e-mail). Só o próprio lê.
- `grupos/{gid}`: nome, vagas e local padrão, código do link de convite.
  - `membros/{uid}`: vínculo com o grupo (status pendente/aprovado/inativo, admin, mensalista, cópia do perfil).
  - `ratings`, `peladas` (com `rsvps`, `votos`, `vnotas`, `decisoes`), `regras`, `config`, `problemas`, `convites/{email}`.
- `codigos/{codigo}`: aponta o link de convite para o grupo.

## Segurança (resumo)

- Tudo que vem de outro usuário passa por `esc()` no HTML e por `jsa()` dentro de `onclick`; fotos só em base64 de imagem.
- As regras isolam os grupos, impedem se dar papel de admin ou mensalista, falsificar e-mail, aceitar convite sem e-mail confirmado e remover quem criou o grupo.

## Testes

| O quê | Onde | Como rodar no computador |
|---|---|---|
| Regras do Firestore (33 casos de ataque e permissão) | `tests/regras.test.mjs` | `npm install` e `npm run test:regras` (precisa de Java 21) |
| Telas: o roteiro do `TESTES.md` automatizado, grupos, convites, segurança, migração (≈290 casos) | `tests/e2e/` | `pip install -r tests/e2e/requirements.txt`, `python -m playwright install chromium` e `python tests/e2e/run.py` |

Os testes de tela abrem o app num Chrome sem interface e trocam o Firebase por um simulador em memória (`tests/e2e/fake/`): não usam internet nem contas reais. O relatório sai em `tests/e2e/saida/relatorio.md`, com captura de tela de cada falha.

Para rodar só uma parte: `python tests/e2e/run.py grupos` (o nome do arquivo `t_*.py`).

Casos que dependem de celular de verdade, de e-mail real ou do Firebase real aparecem no relatório como **manuais**.

## Pipeline (GitHub Actions)

`.github/workflows/testes.yml` roda os dois conjuntos de testes:

- a cada push na branch **`pre-prod`**;
- em todo pull request para a **`main`**;
- quando você pede, na aba **Actions → Testes → Run workflow**.

O resultado aparece no commit (✔ ou ✘). Em cada rodada, a página do workflow mostra o resumo caso a caso, e o artefato **relatorio-telas** traz o relatório e as capturas das falhas.

Fluxo sugerido: trabalhe na `pre-prod`; quando os testes passarem, abra um pull request da `pre-prod` para a `main` e faça o merge. Para o GitHub impedir o merge com teste falhando: **Settings → Branches → Add rule** na `main`, marque **Require status checks to pass** e escolha os dois jobs ("Regras do Firestore" e "Telas").
