# Guia de trabalho — Help Desk

Este arquivo registra os combinados para desenvolver o projeto. Consulte-o antes
de começar uma etapa nova.

## Objetivo

Criar um sistema simples para registrar chamados de suporte, consultar a fila e
atualizar o andamento. O projeto também serve para estudar Flask, Python, SQLite
e testes.

## Escolha da linguagem

Este Help Desk usa **Python + Flask**. Para este projeto, é uma escolha adequada:

- as vagas de suporte analisadas valorizam o fluxo de chamados e atendimento; não
  exigem uma linguagem específica;
- você já usa Python nos projetos públicos;
- Flask e SQLite permitem focar no fluxo do sistema, sem começar por uma estrutura
  grande.

Isso não significa que Python seja sempre a melhor opção:

- **SQL** é a habilidade principal do projeto de dados da Hyperativa;
- **Bash** serve ao script de auditoria Linux;
- para a vaga de desenvolvimento da Visagio, um projeto separado em **C#/.NET**
  seria mais alinhado ao anúncio do que reescrever este Help Desk em outra stack.

Não vamos trocar a linguagem deste projeto agora. Primeiro vamos terminar e
entender um Help Desk pequeno; só mudamos a stack se uma exigência concreta da
vaga justificar o custo.

## Como vamos trabalhar

1. Fazer **uma etapa por vez**.
2. Antes de alterar o código, explicar o que a parte atual faz.
3. Definir o resultado esperado antes de implementar.
4. Manter as mudanças pequenas e executar os testes depois de cada mudança.
5. Explicar o código novo em linguagem simples.
6. Só iniciar a próxima etapa depois de revisar a atual juntos.
7. Não adicionar funcionalidades só para aumentar o tamanho do projeto.
8. Atualizar este guia e o README quando o comportamento mudar.

## Regras de código

- Preferir nomes que expliquem o conteúdo, como `ticket_id`, `requester` e
  `priority`; não criar nomes aleatórios ou abreviações sem necessidade.
- Cada função deve fazer uma tarefa clara.
- Evitar duplicar lógica e evitar dependências que não sejam necessárias.
- Manter os textos da interface em português.
- Usar consultas SQL parametrizadas, como no código atual.
- Não esconder erros: mostrar uma mensagem compreensível e registrar o motivo.
- Não mudar nomes ou estrutura existentes só por preferência; primeiro explicar
  por que a mudança ajuda.

## Estado atual

O protótipo já permite:

- abrir um chamado com título, descrição, solicitante, categoria e prioridade;
- informar uma pessoa responsável pelo atendimento (opcional);
- listar chamados e filtrar por status e prioridade;
- ver os detalhes de um chamado;
- mudar o status para aberto, em andamento ou resolvido;
- ver contagens por status.

O projeto **ainda não** tem login, responsável pelo atendimento, comentários,
histórico de alterações, SLA, anexos ou envio de e-mail. Não apresentar essas
funções como concluídas.

## Etapas

### Etapa 1 — Entender e executar

- Ler `README.md`, `app.py`, `db.py`, `schema.sql`, templates e testes.
- Instalar Flask num ambiente virtual.
- Executar a aplicação e criar um chamado fictício.
- Executar os testes.
- Explicar o fluxo: navegador → rota Flask → validação → SQLite → página.

**Critério para encerrar:** a aplicação roda localmente e o fluxo é compreendido.

### Etapa 2 — Conferir o modelo e as regras

- Entender cada coluna da tabela `tickets`.
- Confirmar categorias, prioridades e status aceitos.
- Verificar como o sistema responde a dados inválidos e a IDs inexistentes.
- Escrever os critérios para a próxima melhoria antes de alterar o schema.

### Etapa 3 — Completar o fluxo de suporte

- Decidir se o MVP precisa de responsável pelo chamado.
- Se aprovado, adicionar responsável e testes correspondentes.
- Depois, decidir e implementar histórico de mudanças sem apagar o registro anterior.
- Preservar os fluxos existentes e validar filtros, status e erros.

### Etapa 4 — Revisar e demonstrar

- Conferir o visual em tela pequena e navegação por teclado.
- Adicionar dados de demonstração fictícios, se forem úteis.
- Atualizar README, capturas de tela e instruções.
- Revisar `.gitignore`, dependências e o que pode ser publicado.

Login, anexos, SLA, e-mail e IA ficam fora do primeiro MVP, a menos que uma vaga
prioritária justifique alguma dessas funções.

## Segurança e limites

- Usar apenas dados fictícios nos testes e capturas.
- O protótipo roda localmente; não publicar como serviço de produção.
- O protótipo não tem login nem permissões por usuário.
- A chave da sessão é gerada localmente; em uma futura implantação deve ser
  definida por variável de ambiente.
- Não incluir senhas, tokens ou dados de clientes no repositório.

## Registro de progresso

Ao terminar cada etapa, anotar aqui:

- **Etapa concluída:**
- **O que foi entendido ou implementado:**
- **Testes executados e resultado:**
- **Dúvidas que ficaram:**
- **Próxima etapa (após revisão):**

### Etapa 1 — execução local (02/12/2026)

- Aplicação iniciada localmente em `http://127.0.0.1:5000`.
- Testes: 4 aprovados.
- Fluxo manual: abriu a lista, criou um chamado, abriu os detalhes e alterou o status.
- Observação: `404` em `/favicon.ico` é apenas a falta de um ícone de aba; não impede o app.
- Observação: o aviso do Flask informa que o servidor embutido é para desenvolvimento local,
  não para produção.
- Próximo passo: entender as rotas em `app.py` e como os campos são guardados no SQLite,
  antes de escolher uma melhoria.

### Etapa seguinte — responsável pelo chamado

- Campo opcional adicionado à criação do chamado.
- Responsável aparece na lista e na página de detalhes.
- Bancos antigos recebem a nova coluna sem apagar chamados existentes.
- Validar com testes, incluindo migração e preservação de dados, antes de publicar.
