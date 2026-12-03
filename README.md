# Help Desk

Aplicação local para registrar solicitações de suporte e acompanhar quem está
responsável por atendê-las.

## Exemplo de uso no trabalho

Uma pessoa do financeiro não consegue imprimir uma nota fiscal:

1. Abre um chamado e descreve o problema.
2. Informa solicitante, categoria e prioridade.
3. A equipe atribui o chamado a uma pessoa responsável.
4. O responsável marca o chamado como **Em andamento**.
5. Depois de resolver o problema, muda o status para **Resolvido**.

Assim, a equipe consegue consultar a fila, filtrar por prioridade ou status e
ver quem está cuidando de cada solicitação. O exemplo é fictício; não use dados
de clientes no projeto.

Em uma empresa, esse tipo de fila evita que pedidos de suporte fiquem perdidos
em e-mails, mensagens ou conversas informais.

## Como obter o projeto

```bash
git clone https://github.com/swmeme/help-desk.git
cd help-desk
```

Se você já tiver o projeto e quiser atualizar:

```bash
git pull
```

## O que o protótipo faz

- registra título, descrição, solicitante, responsável, categoria e prioridade;
- lista os chamados e mostra totais por status;
- filtra por status e prioridade;
- mostra os detalhes de cada chamado;
- permite mudar o status entre **Aberto**, **Em andamento** e **Resolvido**;
- guarda os dados num banco SQLite local.

O responsável é opcional. Se ainda não houver alguém definido, a tela mostra
**Não atribuído**.

## Como funciona

1. A página HTML envia os dados do formulário.
2. O Flask (framework web em Python) recebe e valida os campos.
3. Uma consulta SQL guarda o chamado no SQLite.
4. O Flask consulta o banco e apresenta a lista ou os detalhes atualizados.

O SQLite cria o arquivo `tickets.db` na primeira execução. Se esse arquivo já
existir de uma versão anterior do projeto, o app adiciona a coluna de responsável
sem apagar os chamados existentes.

## Como executar no Windows

É necessário ter Python 3.12 instalado. No PowerShell, nesta pasta:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Abra `http://127.0.0.1:5000` no navegador. Para parar o app, volte ao terminal e
pressione `Ctrl+C`.

O servidor incluído no Flask serve para desenvolvimento local, não para publicar
o sistema na internet.

## Testes

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Os testes cobrem a página inicial, criação e validação de chamados, mudança de
status e atualização do banco de uma versão anterior sem perder registros.

## Arquivos principais

- `app.py`: páginas, validações e ações dos chamados;
- `db.py`: conexão com SQLite e atualização do banco;
- `schema.sql`: tabelas, campos e regras do banco;
- `templates/`: páginas HTML;
- `static/style.css`: aparência das páginas;
- `tests/`: testes automáticos.

## Limitações atuais

É um protótipo de portfólio, não um sistema de produção. Ainda não tem login,
permissões por usuário, histórico de alterações, comentários, anexos,
notificações ou controle de SLA. O status atual não registra quem fez a mudança.
