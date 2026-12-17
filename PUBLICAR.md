# Publicar a Entrega B (grupos)

A ordem importa. As regras novas ainda deixam o app antigo funcionar **até a migração começar**;
a partir daí o modelo antigo fica só para leitura, para nada ser gravado onde o app novo não vê.

## 1. Antes
1. Rode os testes das regras no emulador: `npm install` e depois `npm run test:regras` (precisa de Java). Todos devem passar.
2. Baixe um backup pelo `backup.html` do app atual (logado como admin).

## 2. Firebase (console)
1. **Firestore → Regras:** cole o conteúdo de `firestore.rules` e publique.
2. **Firestore → Índices → Isenções de campo único:** adicione duas, com escopo **Grupo de coleções** ligado:
   - coleção `membros`, campo `uid`
   - coleção `convites`, campo `email`

   (Ou rode `npx firebase deploy --only firestore:rules,firestore:indexes`.) Os índices levam alguns minutos.
3. **Authentication → Modelos → Verificação de endereço de e-mail:** confira se está em português (o convite por e-mail pede essa confirmação).

## 3. Publicar SÓ as páginas de migração e backup
`git add migrar.html backup.html && git commit -m "Página de migração" && git push`

## 4. Migrar (o app antigo para de gravar a partir daqui)
1. Avise no grupo: "app em manutenção por 15 minutos".
2. Abra `migrar.html` logado como admin. **Simular** e confira as contagens.
3. **Migrar.** Todas as conferências precisam estar com ✔. Se cair no meio, rode de novo: ele completa o que faltou e nunca sobrescreve o que já existe.

## 5. Publicar o app novo
Commit e push de todo o resto. Abra o app: você deve cair direto em "Pelada Flor do Araçá".
Quem estiver com o app antigo aberto recebe "Sem permissão" ao confirmar presença; ao recarregar, pega a versão nova.

## 6. Depois (1 a 2 semanas estável, quanto antes melhor)
Apague o bloco "LEGADO" do `firestore.rules` e publique. Enquanto ele existir, quem era aprovado no modelo antigo ainda consegue ler os cadastros antigos (não os novos).

## Voltar atrás
Antes do passo 4: nada muda para os jogadores. Depois do passo 4: apague o documento `grupos/araca` no console (o legado volta a aceitar gravações) e faça `git revert` do app.
