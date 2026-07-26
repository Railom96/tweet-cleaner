# Tweet Cleaner

🇺🇸 **English** | 🇧🇷 **Português**

---

# 🇺🇸 English

Tweet Cleaner is a Python CLI application that reads your exported X (Twitter) archive, lets you preview old tweets, and permanently deletes selected tweets through the X API.

Instead of retrieving your timeline through the API, the application parses your exported archive locally. This significantly reduces X API usage because only the delete requests are sent to the API.

**Dry Run is enabled by default**, and real deletion requires explicit confirmation before any tweet is removed.

---

# Features

- Authentication with the X API
- Local parsing of `data/tweets.js`
- Tweet statistics
- Tweet listing
- Filter tweets by cutoff date
- Filter tweets older than a specified number of days
- Uses the exported X archive instead of retrieving tweets through the API
- Significantly reduces X API credit consumption
- Dry Run enabled by default
- Real deletion through the X API
- Progress bar
- Detailed operation summary
- Robust error handling
- Automatic retries for transient connection failures
- File logging
- Automated unit tests
- Docker support

---

# How it works

The application **does not use the X API to retrieve your tweets**.

Instead, it reads the official account archive downloaded directly from X.

The archive already contains every tweet identifier (ID), allowing the application to perform filtering locally without making expensive API read requests.

The X API is only used when deleting tweets.

This approach minimizes API usage and reduces the amount of API credits required compared to applications that retrieve tweets directly from the API.

---

# Requirements

- Python 3.12+
- An X developer application
- User authentication enabled
- Read and Write permissions
- Available X API credits (required for tweet deletion)
- Your exported X archive containing `tweets.js`

---

# Project structure

```text
tweet-cleaner/
├── data/
│   └── tweets.js              # ignored by Git
├── logs/
│   └── delete.log             # generated at runtime
├── src/
│   ├── cli/menu.py
│   ├── parsers/archive_parser.py
│   ├── utils/dates.py
│   ├── utils/logger.py
│   ├── config.py
│   ├── main.py
│   ├── tweet_service.py
│   └── twitter_client.py
├── tests/
├── .env.example
├── .gitignore
├── Dockerfile
├── LICENSE
├── README.md
└── requirements.txt
```

---

# Installation

```bash
git clone https://github.com/your-username/tweet-cleaner.git

cd tweet-cleaner

python3 -m venv .venv

source .venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
```

Configure your credentials inside `.env`:

```env
API_KEY=
API_SECRET=
ACCESS_TOKEN=
ACCESS_TOKEN_SECRET=
BEARER_TOKEN=
```

The authenticated user must own the tweets being deleted.

---

# Adding your X archive

1. Request your account archive from X.
2. Download the archive.
3. Locate the `tweets.js` file.
4. Copy it to:

```text
data/tweets.js
```

The archive and `.env` are ignored by Git because they contain private information.

---

# Running

```bash
python src/main.py
```

Menu:

```text
[1] Statistics
[2] List Tweets
[3] Delete by Date
[4] Delete older than X days
[5] Toggle Dry Run
[0] Exit
```

---

# Safety

Dry Run is enabled by default.

While enabled, the application never calls the delete endpoint.

It only:

- parses the archive
- filters tweets
- previews results
- writes logs

To permanently delete tweets:

1. Disable Dry Run.
2. Choose the tweets to delete.
3. Type **DELETE** exactly as requested.

Deletion is irreversible.

---

# Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

---

# Docker

Build:

```bash
docker build -t tweet-cleaner .
```

Run:

```bash
docker run --rm -it \
  --env-file .env \
  -v "$(pwd)/data:/app/data:ro" \
  -v "$(pwd)/logs:/app/logs" \
  tweet-cleaner
```

---

# Logs

All operations are recorded in:

```text
logs/delete.log
```

Including:

- previews
- deleted tweets
- skipped tweets
- API errors
- connection retries

---

# Important notes

- The exported archive is a snapshot of your account.
- Tweets created after the archive was generated will not appear.
- Tweets already deleted may return a "Not Found" response.
- Only tweets belonging to the authenticated account can be deleted.
- X API permissions, pricing and limits are controlled by X and may change over time.
- **Tweet deletion currently requires available X API credits.**

## Why use the exported archive?

Retrieving tweets through the X API also consumes API resources.

This project avoids those read requests by using the exported account archive, meaning API requests are only used for the delete operation.

As a result, Tweet Cleaner uses fewer API resources than applications that first retrieve tweets through the API before deleting them.

---

# License

MIT License.

See the [LICENSE](LICENSE) file.

---

---

# 🇧🇷 Português

Tweet Cleaner é uma aplicação de linha de comando (CLI) desenvolvida em Python que utiliza o arquivo de exportação da sua conta do X (Twitter) para visualizar e excluir tweets antigos através da API do X.

Em vez de consultar toda a timeline pela API, a aplicação faz toda a leitura e filtragem localmente utilizando o arquivo exportado da conta. Dessa forma, apenas as requisições de exclusão utilizam a API.

**O modo Dry Run vem habilitado por padrão**, garantindo que nenhuma exclusão seja realizada sem confirmação explícita do usuário.

---

# Funcionalidades

- Autenticação com a API do X
- Leitura local do arquivo `data/tweets.js`
- Estatísticas da conta
- Listagem dos tweets
- Filtro por data
- Filtro por quantidade de dias
- Utiliza o arquivo exportado da conta em vez de consultar a API para listar tweets
- Reduz significativamente o consumo de créditos da API do X
- Dry Run habilitado por padrão
- Exclusão real através da API do X
- Barra de progresso
- Resumo da operação
- Tratamento robusto de erros
- Novas tentativas automáticas para falhas temporárias de conexão
- Logs em arquivo
- Testes automatizados
- Suporte a Docker

---

# Como funciona

O programa **não utiliza a API do X para buscar seus tweets**.

Em vez disso, ele utiliza o arquivo oficial de exportação da conta disponibilizado pelo próprio X.

Esse arquivo contém os identificadores (IDs) de todos os tweets, permitindo que toda a filtragem seja feita localmente, sem consumir créditos da API para operações de leitura.

A API é utilizada apenas na etapa de exclusão dos tweets.

Essa abordagem reduz significativamente o consumo da API quando comparada a aplicações que primeiro consultam todos os tweets pela API para somente depois realizar a exclusão.

---

# Requisitos

- Python 3.12+
- Aplicação registrada no X Developer
- Autenticação do usuário
- Permissão Read and Write
- Créditos disponíveis na API do X (necessários para excluir tweets)
- Arquivo de exportação da conta contendo `tweets.js`

---

# Estrutura do projeto

```text
tweet-cleaner/
├── data/
│   └── tweets.js
├── logs/
│   └── delete.log
├── src/
│   ├── cli/menu.py
│   ├── parsers/archive_parser.py
│   ├── utils/dates.py
│   ├── utils/logger.py
│   ├── config.py
│   ├── main.py
│   ├── tweet_service.py
│   └── twitter_client.py
├── tests/
├── .env.example
├── .gitignore
├── Dockerfile
├── LICENSE
├── README.md
└── requirements.txt
```

---

# Instalação

```bash
git clone https://github.com/your-username/tweet-cleaner.git

cd tweet-cleaner

python3 -m venv .venv

source .venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
```

Configure suas credenciais:

```env
API_KEY=
API_SECRET=
ACCESS_TOKEN=
ACCESS_TOKEN_SECRET=
BEARER_TOKEN=
```

O usuário autenticado deve ser o proprietário dos tweets.

---

# Adicionando o arquivo da conta

1. Solicite o arquivo da sua conta no X.
2. Faça o download.
3. Localize o arquivo `tweets.js`.
4. Copie-o para:

```text
data/tweets.js
```

O arquivo exportado e o `.env` são ignorados pelo Git por conterem informações privadas.

---

# Executando

```bash
python src/main.py
```

Menu:

```text
[1] Estatísticas
[2] Listar Tweets
[3] Excluir por Data
[4] Excluir tweets mais antigos que X dias
[5] Alternar Dry Run
[0] Sair
```

---

# Segurança

O Dry Run inicia habilitado.

Nesse modo o programa **não realiza nenhuma exclusão**.

Ele apenas:

- lê o arquivo exportado
- filtra os tweets
- apresenta uma prévia
- registra logs

Para excluir definitivamente:

1. Desabilite o Dry Run.
2. Escolha os tweets.
3. Digite **DELETE** exatamente como solicitado.

A exclusão é permanente.

---

# Testes

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

---

# Docker

Build:

```bash
docker build -t tweet-cleaner .
```

Execução:

```bash
docker run --rm -it \
  --env-file .env \
  -v "$(pwd)/data:/app/data:ro" \
  -v "$(pwd)/logs:/app/logs" \
  tweet-cleaner
```

---

# Logs

Todas as operações são registradas em:

```text
logs/delete.log
```

Incluindo:

- pré-visualizações
- exclusões
- itens ignorados
- erros da API
- novas tentativas de conexão

---

# Observações importantes

- O arquivo exportado representa um retrato da conta no momento em que foi gerado.
- Tweets publicados após a geração do arquivo não estarão disponíveis.
- Tweets já excluídos podem retornar erro de "Not Found".
- Apenas tweets pertencentes ao usuário autenticado podem ser removidos.
- As permissões, preços e limites da API do X são definidos pelo próprio X e podem ser alterados a qualquer momento.
- **Atualmente, a exclusão de tweets exige créditos disponíveis na API do X.**

## Por que utilizar o arquivo exportado?

Buscar tweets diretamente pela API também consome recursos da API.

Este projeto evita essas chamadas de leitura utilizando o arquivo oficial exportado da conta.

Assim, as requisições para a API ficam restritas praticamente apenas às operações de exclusão, reduzindo o consumo de créditos quando comparado a ferramentas que primeiro consultam todos os tweets pela API para somente depois excluí-los.

---

# Licença

Licença MIT.

Consulte o arquivo [LICENSE](LICENSE).