# Help Desk

Um sistema local para registrar pedidos de suporte e acompanhar o estado de cada
um. Por exemplo: alguém informa que a impressora parou; o chamado é registrado
com uma prioridade e pode ser marcado como aberto, em andamento ou resolvido.

Este é um projeto de estudo. Ele **não é um sistema pronto para uso em produção**:
por enquanto não tem login nem identifica quem alterou um chamado.
Ao executar localmente, o Flask cria uma chave aleatória para as mensagens da
sessão. Em uma futura implantação, a chave deve ser definida pela variável de
ambiente `SECRET_KEY`, nunca escrita no código.

## Exemplo de uso no dia a dia

Imagine que uma pessoa do financeiro não consegue imprimir uma nota fiscal:

1. Ela abre um chamado com o título “Impressora do financeiro não imprime”.
2. Informa seu nome, escolhe a categoria **Hardware**, define a prioridade e
   descreve o problema.
3. O chamado aparece na lista para a equipe de suporte. A equipe pode filtrar
   por prioridade ou status.
4. Ao começar a análise, o status muda para **Em andamento**.
5. Depois que a impressora volta a funcionar, o status muda para **Resolvido**.

Esse exemplo é fictício e serve para demonstrar o fluxo. O protótipo ainda não
envia notificações nem registra quem fez cada alteração.

## Como entender as partes

- **Chamado:** registro de um problema ou solicitação, com descrição e estado.
- **Prioridade:** indica a urgência informada para o atendimento.
- **Status:** mostra em que etapa está o chamado.
- **Flask:** recebe as ações feitas no navegador e escolhe qual página mostrar.
- **SQLite:** guarda os chamados em um arquivo local chamado `tickets.db`.

Em termos simples, quando alguém envia o formulário, o Flask verifica os campos
e pede ao SQLite para guardar os dados. Ao abrir a lista, o programa consulta o
banco e apresenta os chamados numa página.

## O que já funciona

- abrir um chamado com título, descrição, solicitante, categoria e prioridade;
- ver a lista de chamados;
- filtrar por status e prioridade;
- abrir os detalhes de um chamado;
- atualizar o status;
- ver quantos chamados estão em cada status.

## Como executar no Windows

É necessário ter Python 3.12 instalado.

Abra o PowerShell nesta pasta e execute:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Se o PowerShell bloquear a ativação do ambiente, abra um terminal `cmd` e use:

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python app.py
```

Depois, abra `http://127.0.0.1:5000` no navegador. Para parar o servidor, volte
ao terminal e pressione `Ctrl+C`.

Na primeira execução, o programa cria o arquivo local `tickets.db` com a tabela
de chamados. Esse banco não deve ser enviado ao GitHub.

Para uso local, não é necessário configurar `SECRET_KEY`. O valor é gerado
automaticamente ao iniciar o app.

## Testes

Com o ambiente virtual ativado:

```powershell
python -m unittest discover -s tests -v
```

Os testes verificam a página inicial, a criação de chamados, campos obrigatórios
e a atualização do status.

## Como o programa funciona

1. A pessoa preenche um formulário no navegador.
2. O Flask recebe os dados e verifica os campos.
3. Se os dados forem válidos, uma consulta grava o chamado no SQLite.
4. O navegador recebe uma página com a lista ou os detalhes atualizados.

## Arquivos principais

- `app.py`: páginas e regras do sistema;
- `db.py`: abertura e fechamento da conexão com o banco;
- `schema.sql`: estrutura da tabela de chamados;
- `templates/`: páginas HTML;
- `static/style.css`: estilos da interface;
- `tests/`: testes automáticos.

## Próximas melhorias planejadas

O próximo passo será revisar o modelo dos chamados. Depois, podemos adicionar
responsável pelo atendimento e histórico de alterações, um por vez, com testes.
Veja [`GUIA-DE-TRABALHO.md`](GUIA-DE-TRABALHO.md) para os combinados e etapas.
