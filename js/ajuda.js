// Pelada Raiz: textos da aba Ajuda.
// ----------------------------------------------------------------------

function viewAjuda() {
  const hasM = Object.values(U).some((u) => u.mensalista);
  const D = (t, b, o) => `<details class="card" ${o ? "open" : ""}><summary>${t}</summary>${b}</details>`;
  let h = `<h3 style="margin:4px 4px 10px">❓ Ajuda</h3>`;
  h += D("Como entrar no app", `<ul><li><b>Criar conta:</b> informe nome, e-mail, senha (mínimo 6 caracteres), data de nascimento e posição. Todos são obrigatórios. A foto é opcional. A conta é sua no app inteiro; para ver peladas você precisa estar em um grupo.</li>
  <li><b>Entrar:</b> use e-mail e senha, ou toque em <b>Entrar por link no e-mail</b> e abra o link que chegará na sua caixa de entrada (veja o spam).</li>
  <li><b>Esqueci a senha:</b> digite o e-mail na tela de login e toque em "Esqueci minha senha".</li>
  <li>Um administrador também pode cadastrar você direto no grupo dele. Nesse caso a entrada já é aprovada e ele passa a senha inicial.</li>
  <li>Em qualquer lista, <b>toque na foto</b> de um jogador para ampliá-la. As listas de nomes ficam em ordem alfabética e têm um campo de busca.</li></ul>`, true);
  h += D("Grupos e convites", `<ul><li>Ao entrar, se você participa de um só grupo, o app abre direto nele. Se não participa de nenhum ou participa de vários, aparece a tela <b>Meus grupos</b>.</li>
  <li><b>Entrar em um grupo pelo link:</b> abra o link de convite (ou cole o link ou o código na tela Meus grupos). O pedido vai para os administradores do grupo e você entra quando um deles aprovar.</li>
  <li><b>Convite por e-mail:</b> quando um administrador convida o seu e-mail, o convite aparece na tela Meus grupos. Toque em <b>Aceitar</b> e você já entra, sem outra aprovação.</li>
  <li><b>Criar um grupo:</b> na tela Meus grupos, dê um nome e toque em Criar grupo. Você vira o administrador. O grupo começa sem peladas e sem regras.</li>
  <li><b>Trocar de grupo:</b> menu → <b>Trocar de grupo</b>.</li>
  <li><b>Convidar:</b> menu → <b>Convidar</b>. Qualquer jogador pode mandar o link do grupo; convites por e-mail são feitos pelos administradores.</li>
  <li>Notas, mensalistas e administradores são de cada grupo: você pode ter notas diferentes em grupos diferentes.</li>
  <li><b>Sair do grupo:</b> na aba Perfil. Administradores não podem sair (outro admin precisa tirar o acesso de admin antes).</li></ul>`);
  h += D("Quem pode fazer o quê", `<p><b>👤 Jogador</b></p><ul>
  <li>Confirmar ou desistir da presença nas peladas abertas e ver as listas (dentro, espera, fora e sem resposta).</li>
  <li>Copiar a lista (confirmados e espera), ler as Regras da pelada e ver os times sorteados (sem notas).</li>
  <li>Votar nas notas dos outros jogadores depois de uma pelada em que jogou.</li>
  <li>Editar o próprio perfil (foto, nome, nascimento e posição) e relatar problemas.</li></ul>
  <p><b>🔧 Administrador</b>: tudo o que o jogador faz e também:</p><ul>
  <li>Aprovar ou negar pedidos de entrada, convidar por e-mail, cadastrar, editar e remover jogadores do grupo (nota, velocidade, mensalista, admin, foto).</li>
  <li>Mudar o nome do grupo, as vagas padrão e o local padrão das peladas.</li>
  <li>Criar, editar e excluir peladas, já marcando quem está confirmado, e adicionar visitantes.</li>
  <li>Mudar a presença de qualquer jogador e mandar alguém para a espera como punição.</li>
  <li>Sortear os times, finalizar a pelada e apurar a votação (aceitar, ajustar ou negar notas).</li>
  <li>Ver as notas e as médias, editar as Regras da pelada, mandar avisos ao grupo e ler os relatos de problemas.</li></ul>`);
  h += D("Instalar no celular", `<ul><li><b>Android (Chrome):</b> menu ⋮ → "Instalar app".</li><li><b>iPhone (Safari):</b> botão Compartilhar → "Adicionar à Tela de Início".</li></ul>
  <p>No iPhone, o link de login por e-mail abre no Safari e não no app instalado. Para entrar no app instalado, prefira e-mail e senha.</p>`);
  h += D("Meu perfil", `<p>Na aba <b>Perfil</b> você troca a foto e altera nome, data de nascimento e posição (goleiro, zagueiro, meia ou atacante). Nota, velocidade e a condição de mensalista só os administradores podem ver e alterar.</p>`);
  h += D("Confirmar presença", `<ol><li>Na aba <b>Peladas</b>, toque na pelada aberta.</li><li>Toque em <b>Estou dentro</b> ou <b>Estou fora</b>. Você pode mudar enquanto a pelada estiver aberta.</li><li>A tela mostra se você está <b>dentro</b>, na <b>lista de espera</b> (com a sua posição) ou <b>fora</b>.</li></ol>
  <p>Depois que os times são sorteados, as presenças ficam fechadas.</p>`);
  h += D("Regras de vagas e lista de espera", `<ul>
  <li>O administrador define o <b>número máximo de jogadores</b>. Quem passar disso entra na <b>lista de espera</b>.</li>
  <li>Quando alguém sai, o primeiro da espera sobe sozinho para a lista de dentro.</li>
  ${hasM ? `<li><b>Mensalistas têm prioridade nas primeiras 24 horas</b> após a criação da pelada. Nesse período, a vaga de cada mensalista que ainda não respondeu fica reservada.</li>
  <li>Se há mais mensalistas que vagas, os não mensalistas ficam na espera até algum mensalista dizer que está fora.</li>
  <li>Se há menos mensalistas que vagas, os não mensalistas entram direto nas vagas que sobram.</li>
  <li><b>Depois das 24 horas</b> a reserva acaba: as vagas livres são de quem confirmar primeiro, mensalista ou não. Quem confirmou dentro do prazo mantém a vaga.</li>` : ""}
  <li>Na lista de espera vale a ordem em que a pessoa confirmou.</li>
  <li>Ao criar a pelada, o administrador pode já deixar alguns jogadores <b>confirmados</b>. Eles ocupam vagas como quem confirmou primeiro.</li>
  <li><b>Visitantes</b> (convidados sem cadastro, adicionados pelo administrador) também ocupam vagas.</li>
  <li><b>Punição:</b> quem confirmou e não foi pode ser mandado pelo administrador para o <b>fim da lista de espera</b>. Nesse caso a pessoa não sobe sozinha, e mudar a própria resposta não tira a punição. Na hora do sorteio, ela entra nos times se ainda sobrar vaga.</li></ul>`);
  h += D("Copiar a lista de confirmados", `<p>Na tela da pelada, o botão <b>Copiar lista</b> copia os nomes de quem está dentro, em ordem alfabética, e depois a lista de espera, na ordem da fila, para você colar onde precisar (por exemplo, no grupo ou para liberar a entrada).</p>`);
  h += D("Regras da pelada", `<p>No menu, <b>Regras da pelada</b> mostra o texto de regras do grupo.${isAdm() ? " Como administrador, você pode editar esse texto ali mesmo, tocar em Salvar regras para valer para todos. Enquanto o texto estiver vazio, o menu Regras não aparece para os jogadores." : ""}</p>`);
  h += D("Relatar Problemas", `<p>No menu, <b>Relatar Problemas</b> abre um campo para você descrever o que deu errado: em que tela estava, o que tentou fazer e o que apareceu. Os administradores recebem o relato.</p>`);
  h += D("Votação de notas", `<ul>
  <li>Quando o administrador <b>finaliza</b> a pelada, abre uma votação de <b>24 horas</b> só para quem jogou.</li>
  <li>Você dá uma nota <b>inteira de 1 a 10</b> para cada um dos outros jogadores. Não é possível votar em si mesmo.</li>
  <li>Os votos são <b>anônimos</b>. Você pode alterar os seus até o fim do prazo.</li>
  <li>Depois do prazo, os administradores veem a média de cada jogador, arredondada. Se ela for diferente da nota atual, qualquer administrador pode <b>aceitar ou negar</b> a mudança.</li></ul>`);
  h += D("Como os times são sorteados", `<p>O sorteio equilibra os times por <b>nota</b> (médias bem parecidas), <b>resistência</b>, <b>posição</b> (zagueiros, meias e atacantes divididos de forma parecida; goleiro não é obrigatório, mas quando há goleiros eles são espalhados, com no máximo 1 de diferença entre os times) e, com menos peso, a <b>idade</b>. Os times ficam com o mesmo número de jogadores (diferença de no máximo 1). A tela mostra os jogadores de cada time com a posição. Notas e médias só aparecem para os administradores.</p>`);
  if (isAdm()) {
    h += `<h3 style="margin:14px 4px 10px">🔧 Para administradores</h3>`;
    h += D("Criar uma pelada", `<ol><li>Aba <b>Peladas</b> → <b>+ Nova pelada</b>.</li><li>Informe o título, escolha a data no calendário e a hora no relógio, o número máximo de jogadores e, se quiser, o <b>local</b>: cole o link do Waze ou do Google Maps (ou o texto que o app compartilha) ou digite o endereço. Dá para alterar depois no bloco Administrar.</li><li>Toque em <b>Avisar contatos</b> dentro da pelada para mandar o convite ao grupo do WhatsApp.</li></ol>
    <p>O prazo de 24h dos mensalistas conta a partir da criação.</p>`);
    h += D("Gerenciar jogadores", `<ul><li>Aba <b>Jogadores</b> → <b>Cadastrar jogador</b>: informe nome, e-mail, data de nascimento, posição, nota, velocidade/resistência e a senha inicial (mínimo 6 caracteres). Passe essa senha ao jogador.</li>
    <li>Quem pede para entrar pelo link de convite aparece em <b>Aguardando aprovação</b>: toque em <b>Aprovar</b> para liberar ou em <b>Negar</b> para deixar o jogador inativo neste grupo. Inativos podem ser reativados na seção <b>Inativos</b>.</li>
    <li><b>Remover do grupo</b> (dentro de Editar) tira o jogador deste grupo e apaga as notas dele aqui. Ele continua com a conta no app e nos outros grupos, e as vagas dele nas peladas abertas são liberadas.</li>
    <li><b>Editar</b> permite mudar nota (1-10), velocidade/resistência (1-10), marcar <b>mensalista</b>, marcar <b>Administrador</b> e trocar ou remover a <b>foto</b> do jogador. Você não pode remover o seu próprio acesso de admin.</li>
    <li>Jogadores sem nota aparecem em vermelho. No sorteio eles entram com nota 5 e velocidade 5.</li>
    <li>O limite é de 100 jogadores por grupo.</li></ul>`);
    h += D("Editar presenças, sortear e finalizar", `<ul><li>Dentro da pelada, a <b>Lista</b> mostra todos os jogadores (Dentro, Espera, Fora e Sem resposta). Com a pelada aberta, cada linha tem os botões <b>Dentro</b>, <b>Espera</b> e <b>Fora</b> para você mudar qualquer jogador.</li>
    <li>No bloco <b>Administrar</b> dá para mudar o <b>número de vagas</b> enquanto a pelada estiver aberta. Ao aumentar, os primeiros da espera sobem; ao diminuir, os últimos a confirmar vão para a espera. O app mostra quem muda antes de confirmar.</li>
    <li><b>Sortear times</b>: informe em quantos times dividir. Use <b>Sortear de novo</b> se quiser outra divisão ou <b>Cancelar sorteio</b> para reabrir as presenças.</li>
    <li><b>Finalizar pelada</b> encerra a pelada e abre a votação de notas de 24 horas.</li>
    <li>Ao <b>criar a pelada</b> você pode marcar os jogadores que já estão confirmados. Eles entram dentro; quem confirmar depois segue a fila e vai para a espera quando as vagas acabarem.</li>
    <li>Na Lista, o botão <b>Espera</b> manda o jogador para a lista de espera como <b>punição</b> (por exemplo, quem confirmou e não foi). Ele fica no fim da espera, não sobe sozinho e <b>não consegue tirar a punição</b> mudando a própria resposta. Ao <b>sortear os times</b>, ele entra nos confirmados, na sequência, se ainda houver vaga; com a pelada cheia, fica de fora. Só aparece para você a etiqueta <b>punição</b>. Para recolocá-lo dentro antes do sorteio, toque em <b>Dentro</b> na linha dele.</li>
    <li><b>Visitantes</b>: no bloco Visitantes informe idade, posição, nota e velocidade. Eles se chamam Visitante 1, Visitante 2... , entram direto como dentro e valem só para aquela pelada.</li>
    <li>Altere notas antes de sortear: o sorteio usa as notas do momento.</li>
    <li>Os botões da Lista, as vagas e o bloco Visitantes só aparecem com a pelada aberta (antes do sorteio).</li></ul>`);
    h += D("Apurar a votação", `<ul><li>No bloco <b>Apuração</b> você vê quantos jogadores votaram e quem ainda não votou. Dá para <b>encerrar a votação</b> antes das 24h.</li>
    <li>Depois do prazo, aparecem as propostas: nota atual → nota sugerida pela média arredondada, com a média e o número de votos.</li>
    <li>Antes de aceitar, você pode <b>trocar a nota</b> na lista ao lado do nome (por exemplo, sugerida 8, nota atual 6: você pode aplicar 7).</li>
    <li><b>Aceitar</b> aplica a nota escolhida. <b>Negar</b> mantém a nota atual. Qualquer administrador pode decidir, e a decisão fica registrada com a nota sugerida e a aplicada.</li></ul>`);
    h += D("Grupo e avisos", `<ul><li>Na aba <b>Grupo e avisos</b> você muda o nome do grupo, as vagas padrão e o local padrão de uma nova pelada.</li><li>Na mesma aba, cole o <b>link de convite do grupo</b> do WhatsApp. Ele fica guardado só para administradores.</li>
    <li>Dentro de uma pelada, <b>Avisar contatos</b> → <b>Enviar para o grupo</b> copia a mensagem e abre o grupo. É só colar e enviar. O botão <b>Compartilhar</b> permite escolher o grupo dentro do WhatsApp.</li>
    <li>Também dá para cadastrar celulares (com DDD) para avisos individuais por WhatsApp ou SMS.</li>
    <li>A mensagem muda conforme a fase: convite, times sorteados ou votação aberta.</li></ul>`);
  }
  return h + '<p class="m" style="text-align:center">Pelada Raiz</p>';
}
