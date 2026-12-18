# Casos de teste: Pelada Raiz

> **Automatizado.** Este roteiro roda sozinho em `tests/e2e/t_roteiro.py` e `t_roteiro2.py` (mesmos IDs), a cada push na branch `pre-prod`.
> Casos de console (F12) estão em `tests/regras.test.mjs`. Casos que mudaram com os grupos aparecem como "ajustado" no relatório
> (por exemplo: cadastro novo vai para "Meus grupos", máscara de data virou calendário, "Restaurar texto inicial" saiu).
> Ficam manuais só os que precisam de celular, e-mail real ou Firebase real.

**Prioridade:** P1 = crítico (o app não pode ser usado sem isso), P2 = importante, P3 = detalhe.

**Quem é quem nos testes** (use estes nomes ao montar as contas):
- **Administrador (admin):** usuário com a permissão de administrador. É a sua conta.
- **Jogador:** usuário comum, já aprovado por um admin.
- **Usuário pendente:** criou a conta pela tela "Criar conta" e ainda não foi aprovado. Só vê "Aguardando aprovação".
- **Usuário inativo:** teve a entrada negada por um admin (botão Negar). Vê "Acesso indisponível" e some das listas.
- **Mensalista:** jogador marcado como mensalista por um admin (tem prioridade nas primeiras 24 horas).
- **Diarista:** jogador que não é mensalista.

## Preparação do ambiente
- **Contas necessárias:** 2 administradores, 4 jogadores (2 mensalistas e 2 diaristas), 1 usuário pendente e 1 usuário inativo. Para criar o pendente, use "Criar conta". Para criar o inativo, crie outra conta e peça a um admin para tocar em Negar. Contas cadastradas pelo admin (aba Jogadores) já nascem aprovadas e não servem como pendentes.
- **Aparelhos:** Android (Chrome), iPhone (Safari) e um computador. O app instalado na tela inicial deve ser testado nos dois celulares.
- **Antes de começar:** regras do Firestore publicadas e GitHub Pages atualizado. Recarregue o app.
- **Testes que dependem do prazo de 24h:** só dá para executá-los editando as datas `createdAt` ou `votacaoAte` da pelada no Firestore (ou esperando 24 horas). Estão marcados com "(depende do prazo de 24h)".
- **"Console do navegador (F12)":** casos de segurança que pedem para tentar gravar ou ler dados "pelo console". É um teste técnico, feito no computador: aperte F12 no Chrome, aba Console, e execute o comando indicado. Se preferir, pule os casos da seção 14 e peça a alguém técnico.

---

## 1. Cadastro e login

| ID | Prioridade | Caso | Passos | Resultado esperado |
|---|---|---|---|---|
| AUT-01 | P1 | Criar conta válida | Criar conta com nome, e-mail, senha de 6 caracteres, nascimento e posição | Conta criada e tela "Aguardando aprovação" |
| AUT-02 | P1 | Campos obrigatórios | Deixar cada campo vazio, um por vez | Mensagem de erro e conta não criada |
| AUT-03 | P2 | Senha curta | Senha de 5 caracteres | "Senha muito curta (mínimo 6 caracteres)" |
| AUT-04 | P2 | E-mail já cadastrado | Criar conta com e-mail existente | "Este e-mail já está cadastrado" |
| AUT-05 | P2 | E-mail inválido | `abc`, `abc@`, `abc@x` | "E-mail inválido" |
| AUT-06 | P2 | Máscara de data | Digitar `01012000` | Vira `01/01/2000`; aceita só números |
| AUT-07 | P2 | Datas inválidas | Na tela Criar conta, digitar uma de cada vez: `31/02/2000` (dia que não existe), `00/10/2000` (dia zero), `10/10/1800` (ano antes de 1900) e uma data no futuro | Todas recusadas, com o aviso "Informe a data de nascimento válida (dd/mm/aaaa)" |
| AUT-08 | P2 | Foto opcional | Criar conta sem foto, outra com foto | As duas funcionam; sem foto aparece a inicial do nome |
| AUT-09 | P3 | Foto grande | Foto de 12 MB | Redimensionada, salva sem erro |
| AUT-10 | P3 | Arquivo que não é imagem | Escolher um PDF como foto | "Não foi possível ler essa imagem" |
| AUT-11 | P1 | Login e-mail e senha | Login com conta aprovada | Entra na tela de peladas |
| AUT-12 | P1 | Senha errada | Senha incorreta | "E-mail ou senha incorretos" |
| AUT-13 | P2 | Entrar por link no e-mail (sem senha) | Na tela de login, digitar o e-mail e tocar em "Entrar por link no e-mail". Abrir o e-mail recebido (veja o spam) e tocar no link, no mesmo navegador | Conta existente: entra e mostra as peladas. E-mail novo: abre "Complete seu cadastro" e, depois de salvar, a conta fica pendente. Pré-requisito: método "Link de e-mail" ativo no Firebase |
| AUT-14 | P2 | Link de login expirado ou já usado | Pedir o link de login por e-mail e abri-lo (funciona). Abrir o mesmo link de novo. Para expirado, abrir um link muito antigo | Link reutilizado: "Link inválido ou já usado. Peça outro." Link expirado: "Link expirado. Peça outro." |
| AUT-15 | P2 | Esqueci a senha | Pedir redefinição | E-mail de redefinição chega |
| AUT-16 | P2 | Completar cadastro | Entrar por link com e-mail novo, preencher dados | Cria perfil como pendente |
| AUT-17 | P2 | Sair da conta | Menu → Sair | Volta ao login e não mostra mais os dados |
| AUT-18 | P3 | Muitas tentativas | 10 logins errados seguidos | "Muitas tentativas. Aguarde" |
| AUT-19 | P2 | IPhone: link no app instalado | Abrir o link do e-mail com o app instalado | Abre no Safari, não no app (comportamento conhecido, explicado na Ajuda) |

## 2. Aprovação de acesso

| ID | Prioridade | Caso | Passos | Resultado esperado |
|---|---|---|---|---|
| APR-01 | P1 | Usuário pendente não vê dados | Criar uma conta nova em "Criar conta" e entrar com ela (sem nenhum admin aprovar) | Aparece só "Aguardando aprovação" e o botão Sair. Sem menu lateral e sem peladas |
| APR-02 | P1 | Usuário pendente bloqueado no servidor | Com usuário pendente logado, tentar ler `peladas` e `users` pelo console do navegador (F12) | `permission-denied` |
| APR-03 | P1 | Aviso ao admin | Administrador abre o app com um usuário pendente existente | Menu "Jogadores (1)" e seção "Aguardando aprovação" |
| APR-04 | P1 | Aprovar | Administrador toca em Aprovar | Usuário pendente passa a ver as peladas sem refazer login |
| APR-05 | P1 | Negar | Administrador toca em Negar e confirma | Usuário fica inativo e some de todas as listas |
| APR-06 | P1 | Usuário inativo bloqueado | Entrar com a conta do usuário inativo (a que teve a entrada negada) | Aparece só "Acesso indisponível" e o botão Sair |
| APR-07 | P2 | Usuário inativo não aparece | Conferir listas de dentro/fora/sem resposta, presenças, votação e jogadores | O usuário inativo não aparece em nenhuma |
| APR-08 | P2 | Reativar | Administrador reativa pela seção Inativos | O usuário volta a ter acesso |
| APR-09 | P1 | [OBSOLETO] Conta antiga sem campo de status | Não executar | Substituído pelo APR-14. Todas as contas agora têm status |
| APR-10 | P1 | Auto-aprovação | Usuário pendente tenta, pelo console do navegador (F12), mudar o próprio `status` para aprovado | Recusado |
| APR-11 | P1 | Auto-promoção | Jogador tenta, pelo console do navegador (F12), gravar `admin:true` | Recusado |
| APR-12 | P2 | Cadastro feito pelo admin | Administrador cadastra um jogador | Entra já aprovado, com a senha inicial |
| APR-13 | P2 | Cancelar a pergunta ao tocar em Negar | Admin: Jogadores → Aguardando aprovação → Negar. Na pergunta "Negar a entrada?", tocar em Cancelar | O jogador continua em "Aguardando aprovação" (não virou inativo) e ainda pode ser aprovado depois. O botão Aprovar não tem pergunta |
| APR-14 | P1 | Conta sem campo de status é tratada como pendente | Em uma conta de teste (nunca na sua de admin), abrir o documento no Firestore, coleção users, e apagar o campo `status`. Entrar com essa conta | Aparece "Aguardando aprovação". Depois de recolocar `status` = `aprovado`, ela entra normalmente |

## 3. Perfis e permissões

| ID | Prioridade | Caso | Passos | Resultado esperado |
|---|---|---|---|---|
| PER-01 | P1 | Menu do jogador | Abrir o menu como jogador | Peladas, Regras, Perfil, Ajuda, Relatar Problemas, Sair. Sem Jogadores/Avisos/Problemas |
| PER-02 | P1 | Notas escondidas | Como jogador, abrir times, lista de jogadores, perfil | Nenhuma nota ou velocidade visível |
| PER-03 | P1 | Notas no servidor | Como jogador, ler `ratings` pelo console do navegador (F12) | `permission-denied` |
| PER-04 | P1 | Jogador edita o perfil | Mudar nome, nascimento, posição e foto | Salva |
| PER-05 | P1 | Jogador não edita campos restritos | Alterar `mensalista` pelo console do navegador (F12) | Recusado |
| PER-06 | P1 | Admin edita jogador | Alterar nota, velocidade, mensalista e admin | Salva e reflete nas telas |
| PER-07 | P2 | Admin não se rebaixa | Abrir o próprio cadastro | Checkbox de Administrador desabilitado |
| PER-08 | P2 | Promover admin | Marcar Administrador em outro jogador | Ele passa a ver o menu de admin |
| PER-09 | P2 | Excluir jogador | Excluir um jogador | Some do sistema. Não dá para excluir a si mesmo |
| PER-10 | P1 | Jogador não cria pelada | Tentar criar pelada pelo console do navegador (F12) | Recusado |

## 4. Peladas: criar e editar

| ID | Prioridade | Caso | Passos | Resultado esperado |
|---|---|---|---|---|
| PEL-01 | P1 | Criar pelada | Preencher título, data, hora e máximo | Aparece na lista |
| PEL-02 | P1 | Máscara de data e hora | Digitar `25122026` e `1930` | `25/12/2026` e `19:30` |
| PEL-03 | P2 | Hora 24h inválida | `24:00`, `19:60`, `7:5` | Recusada |
| PEL-04 | P2 | Data inválida | `31/02/2026` | Recusada |
| PEL-05 | P2 | Máximo inválido | `0`, `1`, vazio, `abc` | Recusado |
| PEL-06 | P2 | Local padrão | Abrir Nova pelada | Campo vem preenchido com o link padrão |
| PEL-07 | P2 | Local por link | Colar link do Waze e do Google Maps | Aceito; aparece "Abrir no mapa" |
| PEL-08 | P2 | Texto compartilhado | Colar o texto que o Waze compartilha, com o link no meio | O link é extraído |
| PEL-09 | P1 | Link malicioso | `https://google.com.evil.com/maps` e `https://evil.com` | Recusados |
| PEL-10 | P3 | Endereço digitado | `Rua X, 100` | Aceito; o link do mapa busca esse endereço |
| PEL-11 | P3 | Local vazio | Apagar o campo | Cria sem local |
| PEL-12 | P2 | Editar local | Bloco Administrar → Salvar local | Atualiza para todos |
| PEL-13 | P2 | Excluir pelada | Excluir e confirmar | Some da lista. Cancelar não exclui |
| PEL-14 | P2 | Ordem da lista | Criar peladas de datas diferentes | Mais recente primeiro |
| PEL-15 | P1 | Confirmados na criação | Em Nova pelada, marcar 5 jogadores e criar | Os 5 aparecem em Dentro, sem precisarem confirmar |
| PEL-16 | P2 | Busca na seleção | Digitar parte do nome na lista de confirmados | Filtra; a seleção feita é mantida |
| PEL-17 | P2 | Ordem e só aprovados | Conferir a lista de seleção | Alfabética; sem pendentes nem inativos |
| PEL-18 | P2 | Nenhum marcado | Criar sem marcar ninguém | Pelada criada normalmente, sem presenças |
| PEL-19 | P2 | Seleção reiniciada | Criar uma pelada com marcados e abrir Nova pelada de novo | Nenhum jogador vem marcado |
| PEL-20 | P1 | Marcados contam as vagas | Máximo 4, marcar 4 e depois um quinto jogador confirmar | Quinto vai para a espera |
| PEL-21 | P1 | Menos marcados que vagas | Máximo 6, marcar 3; 5 outros confirmam | 3 + 3 dentro; os dois últimos na espera |
| PEL-22 | P2 | Mais marcados que vagas | Máximo 4, marcar 6 | 4 dentro, 2 na espera, na ordem de chegada |
| PEL-23 | P2 | Marcado pode desistir | Jogador marcado toca em Estou fora | Sai de Dentro; o primeiro da espera sobe |
| PEL-24 | P2 | Marcados e mensalistas (depende do prazo de 24h) | Marcar diaristas com mensalistas sem resposta | Marcados mantêm a vaga; as vagas dos mensalistas pendentes continuam reservadas |
| PEL-25 | P1 | Segurança | Jogador tenta gravar resposta de presença de outro com `pre:true` | Recusado |

## 5. Presença, vagas e lista de espera

Considere máximo = 4 em todos os casos desta seção.

| ID | Prioridade | Caso | Passos | Resultado esperado |
|---|---|---|---|---|
| PRE-01 | P1 | Dentro e fora | Jogador toca em Estou dentro, depois Estou fora | Estado muda; fora mostra o ✕ vermelho |
| PRE-02 | P1 | Excedente vai para a espera | 5 diaristas confirmam | 4 dentro, o 5º em espera na posição 1 |
| PRE-03 | P1 | Promoção automática | Um dos 4 muda para fora | O primeiro da espera sobe |
| PRE-04 | P1 | Ordem da espera | 3 pessoas entram na espera em horários diferentes | Fila por ordem de confirmação |
| PRE-05 | P1 | Reserva de mensalistas (depende do prazo de 24h) | 2 mensalistas sem resposta, pelada com menos de 24h, 4 diaristas confirmam | Só 2 diaristas entram; as vagas dos mensalistas ficam reservadas |
| PRE-06 | P1 | Mensalistas ≥ vagas (depende do prazo de 24h) | 4 mensalistas no grupo, 1 diarista confirma na janela de 24h | Diarista na espera |
| PRE-07 | P1 | Mensalistas < vagas | 1 mensalista no grupo, vagas 4 | Diaristas entram direto nas vagas que sobram |
| PRE-08 | P1 | Após 24h (depende do prazo de 24h) | Passar das 24h com mensalista sem responder | Vagas livres vão para quem confirmar primeiro |
| PRE-09 | P1 | Mantém a vaga (depende do prazo de 24h) | Mensalista confirma dentro do prazo, depois passam as 24h | Continua dentro |
| PRE-10 | P2 | Mensalista que desiste libera a vaga | Mensalista diz fora na janela | Um diarista da espera sobe |
| PRE-11 | P2 | Admin edita presença | Administrador muda dentro/fora de outro jogador | Reflete na hora para todos |
| PRE-12 | P1 | Sem mensalistas | Grupo sem nenhum mensalista | Nenhuma mensagem de mensalista na pelada nem na Ajuda |
| PRE-13 | P2 | Com mensalistas | Marcar 1 jogador como mensalista | Mensagem de prazo e regras na Ajuda aparecem |
| PRE-14 | P2 | Pelada fechada | Depois do sorteio, jogador tenta mudar a presença | Botões somem; o servidor recusa |
| PRE-15 | P1 | Presença de outro | Jogador tenta gravar o resposta de presença de outro usuário pelo console do navegador (F12) | Recusado |
| PRE-16 | P2 | Tempo real | Dois aparelhos abertos, um confirma | O outro atualiza sem recarregar |
| PRE-17 | P3 | Contadores | Conferir "Vagas x/y" e "Espera n" | Batem com as listas |
| PRE-18 | P1 | Botão Espera só para administrador | Entrar como administrador e como jogador | Botão ⏳ Espera visível só para o administrador, na lista de Dentro, com a pelada aberta |
| PRE-19 | P1 | Enviar para a espera | Administrador toca em ⏳ Espera e confirma | Jogador sai de Dentro e aparece no fim da lista de espera com a etiqueta "punição" (só o administrador vê a etiqueta) |
| PRE-20 | P1 | Cancelar o diálogo | Administrador toca em ⏳ Espera e cancela | Nada muda |
| PRE-21 | P1 | Primeiro da espera sobe | Pelada cheia com espera; administrador pune um de Dentro | O primeiro da espera (não punido) sobe |
| PRE-22 | P1 | Punido não sobe sozinho | Sobrar vaga com o punido na espera | Ele continua na espera |
| PRE-23 | P2 | Ordem entre punidos | Punir 2 jogadores em momentos diferentes | Ficam no fim da espera, depois dos não punidos, na ordem em que foram punidos |
| PRE-24 | P2 | Visitante | Conferir a linha do visitante em Dentro | Sem botão ⏳ Espera (só ✕ no bloco Visitantes) |
| PRE-25 | P2 | Pelada sorteada | Após o sorteio | Botão ⏳ Espera não aparece |
| PRE-26 | P2 | Recolocar dentro | Administrador usa Presenças (editar) → Dentro no punido | Volta para Dentro (no fim da fila) e a etiqueta some |
| PRE-27 | P2 | Punido muda a própria resposta | Punido toca em Estou fora e depois em Estou dentro | Continua punido: volta para o fim da espera, com a etiqueta punição. Só o admin tira a punição |
| PRE-28 | P2 | Punido toca em Estou dentro | Punido toca em Estou dentro sem ter ido para fora | Nada muda; continua na espera |
| PRE-29 | P2 | Punir mensalista (depende do prazo de 24h) | Punir um mensalista na janela de 24h | Perde a prioridade e vai para a espera |
| PRE-30 | P1 | Segurança da resposta de presença | Pelo console do navegador (F12), o jogador tenta gravar a própria resposta com `pre:true` (prioridade) ou sem a punição que tinha | Recusado. Gravar `espera:false` sem estar punido é aceito e não muda nada |
| PRE-31 | P1 | Furar a fila com horário falso | Pelo console do navegador (F12), o jogador grava a própria resposta com um horário antigo | Recusado: o horário precisa ser o do momento da gravação |

## 6. Visitantes

| ID | Prioridade | Caso | Passos | Resultado esperado |
|---|---|---|---|---|
| VIS-01 | P1 | Adicionar visitante | Informar idade, posição, nota e velocidade | Aparece como "Visitante 1" em Dentro |
| VIS-02 | P1 | Numeração | Adicionar 3 visitantes | Visitante 1, 2 e 3 |
| VIS-03 | P2 | Numeração após remover | Remover o 2 e adicionar outro | Recebe o número seguinte ao maior (4), sem repetir |
| VIS-04 | P2 | Idade inválida | Vazio, `3`, `120` | Recusada |
| VIS-05 | P1 | Ocupa vaga | Pelada cheia e adicionar visitante | Entra em Dentro e empurra o último para a espera |
| VIS-06 | P1 | Entra no sorteio | Sortear com visitantes | Aparecem nos times com a posição informada |
| VIS-07 | P1 | Notas protegidas | Jogador tenta ler `vnotas` | Recusado; jogador não vê nota do visitante |
| VIS-08 | P2 | Não persiste | Abrir outra pelada | Visitantes só existem na pelada de origem |
| VIS-09 | P2 | Remover | Tocar em ✕ | Some das listas |
| VIS-10 | P2 | Visibilidade do bloco | Entrar como jogador | O bloco Visitantes não aparece |
| VIS-11 | P2 | Pelada sorteada | Após o sorteio | O bloco some |
| VIS-12 | P3 | Visitante na votação | Finalizar pelada com visitante | Ele não aparece para ser votado e nada quebra |

## 7. Sorteio e times

| ID | Prioridade | Caso | Passos | Resultado esperado |
|---|---|---|---|---|
| SOR-01 | P1 | Sortear | Com 10 dentro, 2 times | Times com 5 e 5 |
| SOR-02 | P1 | Diferença máxima de 1 | 11 jogadores em 2 times; 10 jogadores em 3 | Tamanhos 6/5 e 4/3/3 |
| SOR-03 | P1 | Equilíbrio de nota | Jogadores com notas variadas | Médias dos times próximas |
| SOR-04 | P2 | Goleiros espalhados (goleiro não é obrigatório) | Sortear com 0, 1, 2 e 5 goleiros em 2 ou 4 times | Sem goleiros: sorteia normalmente. Com goleiros: diferença máxima de 1 goleiro entre os times |
| SOR-05 | P2 | Resistência e idade | Conferir médias de resistência e idade | Valores parecidos entre os times |
| SOR-06 | P2 | Número de times inválido | `1`, `0`, mais times que jogadores | "Número de times inválido" |
| SOR-07 | P2 | Menos de 2 jogadores | Sortear com 1 dentro | Aviso de que são precisos 2 |
| SOR-08 | P2 | Jogador sem nota | Incluir um sem nota | Entra com nota 5 e velocidade 5 |
| SOR-09 | P1 | Notas só para administrador | Ver a tela de times como administrador e como jogador | Administrador vê médias; jogador só vê nomes e posições |
| SOR-10 | P2 | Sortear de novo | Tocar em Sortear de novo | Nova divisão |
| SOR-11 | P2 | Cancelar sorteio | Cancelar sorteio (reabrir) | A pelada reabre e os times somem |
| SOR-12 | P2 | Ordem alfabética nos times | Conferir cada time | Nomes em ordem alfabética |
| SOR-13 | P3 | Desempenho | 40 jogadores em 4 times | Sorteio em poucos segundos |
| SOR-14 | P3 | Caso extremo | Todos com a mesma nota e a mesma posição | Divide sem erro |
| SOR-15 | P1 | Punidos entram no sorteio | Máximo 20, 18 dentro e 2 punidos; tocar em Sortear | Contagem de 20 e os 2 punidos aparecem nos times |
| SOR-16 | P1 | Ordem da sequência | 19 dentro, 2 punidos, máximo 20 | Entra só o primeiro punido; o outro continua na espera |
| SOR-17 | P1 | Pelada cheia | 20 dentro, máximo 20, 1 punido | O punido fica de fora (limite respeitado) |
| SOR-18 | P2 | Contagem no botão | Comparar "Sortear times (n jogadores)" com o modal | Mesmo número |
| SOR-19 | P2 | Sortear de novo | Sortear de novo após punidos terem entrado | Mesma lista de jogadores |
| SOR-20 | P2 | Cancelar sorteio | Cancelar sorteio (reabrir) | Punidos voltam para a espera |
| SOR-21 | P2 | Punido vira participante | Finalizar a pelada | Punido que entrou nos times pode votar e ser votado |
| SOR-22 | P3 | Lista copiada | Copiar lista antes do sorteio | Não inclui punidos; depois do sorteio os times têm todos |

## 8. Finalização e votação de notas

| ID | Prioridade | Caso | Passos | Resultado esperado |
|---|---|---|---|---|
| VOT-01 | P1 | Finalizar | Administrador finaliza e confirma | Status "Finalizada" e votação aberta |
| VOT-02 | P1 | Só participantes | Votar com quem não jogou | Vê "Só quem jogou pode votar"; o servidor recusa |
| VOT-03 | P1 | Não vota em si | Conferir a lista de votação | O próprio nome não aparece |
| VOT-04 | P1 | Notas inteiras de 1 a 10 | Votar | Seleção única (uma nota por jogador) |
| VOT-05 | P1 | Valores inválidos | Pelo console, gravar nota 0, 11, 7.5 | Recusado ou ignorado na apuração |
| VOT-06 | P1 | Alterar o voto | Votar de novo antes do prazo | O voto novo substitui o antigo |
| VOT-07 | P1 | Voto anônimo | Jogador tenta ler votos de outros | Recusado |
| VOT-08 | P1 | Prazo de 24h (depende do prazo de 24h) | Votar depois do prazo | Recusado e tela "Votação encerrada" |
| VOT-09 | P1 | Contador | Administrador abre a apuração | "X de Y jogadores votaram", com a lista de quem falta em ordem alfabética |
| VOT-10 | P1 | Encerrar antes | Administrador toca em Encerrar votação agora | Votação fecha na hora |
| VOT-11 | P1 | Média arredondada | Votos 7, 8, 8 | Média 7,67 vira proposta de 8 |
| VOT-12 | P2 | Proposta igual à nota atual | Média arredondada = nota guardada | Não gera proposta |
| VOT-13 | P1 | Aceitar | Administrador aceita uma proposta | Nota oficial atualizada; a decisão aparece em "Decididas" no formato nome (aceita: nota antiga → nota nova) |
| VOT-14 | P1 | Negar | Administrador nega | Nota fica igual |
| VOT-15 | P2 | Qualquer admin decide | Segundo administrador decide | Funciona |
| VOT-16 | P2 | Arredondamento | Média 7,5 | 8 |
| VOT-17 | P2 | Voto parcial | Votar em apenas alguns jogadores | Só esses recebem votos |
| VOT-18 | P3 | Votar sem nenhuma nota | Tocar em Enviar sem escolher | "Dê pelo menos uma nota" |

## 9. Fotos, ordem e busca

| ID | Prioridade | Caso | Passos | Resultado esperado |
|---|---|---|---|---|
| UX-01 | P1 | Ampliar foto | Tocar na foto de um jogador em cada lista | Abre ampliada; tocar fora fecha |
| UX-02 | P2 | Ampliar no card clicável | Tocar na foto em um card que abre a pelada | Amplia a foto e não abre a pelada |
| UX-03 | P2 | Jogador sem foto | Tocar na inicial | Nada acontece |
| UX-04 | P1 | Ordem alfabética | Conferir todas as listas de nomes | A–Z; "Álvaro" vem junto de "Alvaro" |
| UX-05 | P1 | Busca | Digitar parte do nome | Filtra em tempo real |
| UX-06 | P2 | Busca sem acento | `joao` encontra `João` | Encontra |
| UX-07 | P2 | Busca sem resultado | Texto inexistente | Lista vazia sem erro |
| UX-08 | P2 | Busca não perde o foco | Digitar enquanto outro jogador confirma presença | Teclado e texto são mantidos |
| UX-09 | P3 | Limpar a busca | Apagar o texto | Todos voltam |
| UX-10 | P3 | Busca por escopo | Filtrar na pelada e abrir Jogadores | Os filtros são independentes |

## 10. Copiar lista e regras da pelada

| ID | Prioridade | Caso | Passos | Resultado esperado |
|---|---|---|---|---|
| CPL-01 | P1 | Botão visível para todos | Entrar como jogador e administrador | Botão presente nos dois |
| CPL-02 | P1 | Conteúdo copiado | Copiar e colar no WhatsApp | Título, data e nomes numerados em ordem alfabética |
| CPL-03 | P2 | Inclui visitantes | Pelada com visitantes | Eles aparecem na lista |
| CPL-04 | P2 | Não inclui espera, fora e sem resposta | Conferir o texto | Só confirmados |
| CPL-05 | P2 | Lista vazia | Pelada sem confirmados | "(ninguém ainda)" |
| CPL-06 | P2 | IPhone | Copiar no Safari e no app instalado | Funciona (usa alternativa se a permissão for negada) |
| RGR-01 | P1 | Administrador edita | Salvar texto de regras | Salvo |
| RGR-02 | P1 | Jogador só lê | Abrir como jogador | Texto exibido sem campo de edição |
| RGR-03 | P1 | Jogador não grava | Tentar gravar `regras/geral` pelo console do navegador (F12) | Recusado |
| RGR-04 | P2 | Quebras de linha | Texto com várias linhas | Preservadas |
| RGR-05 | P1 | Segurança (injeção de código) | Salvar `<script>alert(1)</script>` | Aparece como texto, sem executar |
| RGR-06 | P1 | Texto inicial | Abrir Regras como jogador e como administrador sem nada salvo | Aparece o texto inicial completo (limite de 20, times 19:20, 10 minutos, carrinho, chuteira etc.) com os separadores ―X― |
| RGR-08 | P2 | Edição do texto inicial | Administrador altera uma frase e salva; jogador recarrega | Jogador vê o texto novo |
| RGR-09 | P2 | Restaurar texto inicial | Administrador toca em Restaurar texto inicial e confirma | Caixa volta ao texto original; só vale para todos depois de Salvar |
| RGR-10 | P3 | Acentos e aspas | Conferir ç, ã, “ ” e — no texto | Exibidos corretamente |
| RGR-07 | P3 | Limite | Texto de 5000+ caracteres | Cortado em 5000 |

## 11. Avisos e WhatsApp

| ID | Prioridade | Caso | Passos | Resultado esperado |
|---|---|---|---|---|
| AVI-01 | P1 | Salvar link do grupo | Colar o link de convite | Salvo |
| AVI-02 | P1 | Link inválido | `https://evil.com` | Recusado |
| AVI-03 | P1 | Enviar para o grupo | Avisar contatos → Enviar para o grupo | Mensagem copiada e o WhatsApp abre no grupo |
| AVI-04 | P2 | Compartilhar | Tocar em Compartilhar | Abre o seletor do celular |
| AVI-05 | P2 | Conteúdo por fase | Pelada aberta, sorteada, com votação | Convite, times (sem médias) e aviso de votação |
| AVI-06 | P2 | Contato individual | Adicionar `81999998888` | Guardado como `5581999998888`; WhatsApp e SMS abrem com a mensagem |
| AVI-07 | P2 | Número inválido | `123` | Recusado |
| AVI-08 | P1 | Jogador não vê o link do grupo | Ler `config/contatos` pelo console do navegador (F12) | Recusado |
| AVI-09 | P2 | Remover contato | Tocar em ✕ | Some |

## 12. Relatar problemas

| ID | Prioridade | Caso | Passos | Resultado esperado |
|---|---|---|---|---|
| REL-01 | P1 | Nome do menu | Abrir o menu | "Relatar Problemas" |
| REL-02 | P1 | Enviar | Texto com 10+ caracteres | Confirmação de envio |
| REL-03 | P2 | Texto curto | Menos de 10 caracteres | Pede mais detalhes |
| REL-04 | P2 | Limite | 1000+ caracteres | Cortado em 1000 |
| REL-05 | P1 | Caixa do admin | Administrador abre Problemas | Relato com nome, e-mail, data, aparelho e contador no menu |
| REL-06 | P2 | Resolver, reabrir e excluir | Usar os três botões | Funcionam |
| REL-07 | P1 | Privacidade | Jogador tenta ler `problemas` | Recusado |
| REL-08 | P2 | Pendente e inativo enviam | Tentar relatar sendo pendente | Recusado (só aprovados) |

## 13. Interface, app instalado e compatibilidade

| ID | Prioridade | Caso | Passos | Resultado esperado |
|---|---|---|---|---|
| PWA-01 | P1 | Título e nome | Conferir aba, cabeçalho e ícone instalado | "Pelada Flor do Araçá" (ícone: "Flor do Araçá") |
| PWA-02 | P1 | Instalar no Android | Menu ⋮ → Instalar app | Ícone com o logo, abre em tela cheia |
| PWA-03 | P1 | Instalar no iPhone | Compartilhar → Tela de Início | Idem |
| PWA-04 | P1 | Atualização | Publicar versão nova e reabrir o app | Pega a versão nova em até 2 aberturas |
| PWA-05 | P2 | Sem internet | Abrir sem conexão | Mensagem de erro clara; sem tela branca |
| PWA-06 | P2 | Menu lateral | Abrir, fechar por fora, navegar | Funciona; destaca a aba atual |
| PWA-07 | P2 | Cabeçalho | Nome longo, tela de 320 px | Sem quebra feia; título não se parte |
| PWA-08 | P2 | Modo escuro | Ativar no celular | Texto legível |
| PWA-09 | P2 | Teclado | Abrir campos com o teclado aberto | Botões continuam acessíveis |
| PWA-10 | P3 | Rotação | Girar a tela | Layout se ajusta |
| PWA-11 | P3 | Navegadores | Chrome, Safari, Firefox | Mesma funcionalidade |
| PWA-12 | P2 | Ajuda | Ler cada seção como jogador e como administrador | Texto coerente com as regras atuais; seção de admin só para administrador |
| PWA-14 | P2 | Ajuda atualizada | Ler a Ajuda como administrador | Menciona confirmados na criação, botão ⏳ Espera (punição), regras e cópia de lista |
| PWA-15 | P2 | Menu Regras | Abrir o menu como jogador e administrador | Item "Regras da pelada" visível nos dois |
| PWA-13 | P3 | Acessibilidade | Zoom de 200%, leitor de tela | Utilizável |

## 14. Segurança e regras do Firestore (executar com console aberto)

| ID | Prioridade | Caso | Esperado |
|---|---|---|---|
| SEC-01 | P1 | Usuário anônimo lê qualquer coleção | Recusado |
| SEC-02 | P1 | Jogador grava em `peladas` | Recusado |
| SEC-03 | P1 | Jogador cria usuário com `admin:true` ou `mensalista:true` | Recusado |
| SEC-04 | P1 | Cadastro com `status:'aprovado'` por conta própria | Recusado |
| SEC-05 | P1 | Foto maior que 30 000 caracteres | Recusada |
| SEC-06 | P1 | Voto em jogador fora da pelada | Recusado |
| SEC-07 | P1 | Voto depois do prazo | Recusado |
| SEC-08 | P1 | Gravar voto em nome de outro | Recusado |
| SEC-09 | P1 | Injeção de HTML em nome, título, relato e local | Exibido como texto |
| SEC-10 | P2 | `firebaseConfig` público | Esperado e normal: a proteção está nas regras |
| SEC-11 | P2 | Fotos não vazam para pendente e inativo | `users` ilegível para eles |
| SEC-12 | P3 | Rate limit de relatos | Observar abuso (sem proteção no momento: risco aceito) |

---

## Roteiro de fumaça (10 minutos, antes de cada publicação)
1. Login como administrador → criar pelada → confirmar com 3 contas → adicionar 1 visitante.
2. Conferir a espera quando o máximo é ultrapassado.
3. Sortear em 2 times → conferir que só o administrador vê as médias.
4. Copiar a lista de confirmados.
5. Finalizar → votar com 2 contas → administrador aceita uma nota.
6. Criar conta nova → ver "Aguardando" → aprovar → ver as peladas.

## Lacunas conhecidas (risco a decidir)
- Peladas antigas mantêm no banco as médias dos times, legíveis por quem inspecionar a rede.
- Não existe limite de quantidade de relatos de problema por usuário.
- Testes automatizados: ver README (seção Testes). Continuam manuais os casos de celular, e-mail real e Firebase real.
- O Firebase Auth não permite senha de 4 caracteres (mínimo 6).
