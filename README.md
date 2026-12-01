# LinkedIn Jobs Search Tool

[English](#english) | [Português (Brasil)](#português-brasil)

---

## English

A command-line tool that searches for jobs on LinkedIn and outputs the results as JSON. It uses LinkedIn's public guest job search and extracts job data from the JSON-LD embedded in the page HTML. No login or API key is required.

### Requirements

- Python 3.8+
- [`requests`](https://pypi.org/project/requests/)

### Installation

```bash
git clone scrape-linkedin-jobs
cd scrape-linkedin-jobs
pip install requests
```

### Usage

```bash
python linkedin_jobs.py <keywords> [location] [options]
```

#### Arguments

| Argument | Description |
| --- | --- |
| `keywords` | Job search keywords (required), e.g. `"software engineer"` |
| `location` | Location filter (optional), e.g. `"São Paulo"`, `"Remote"`, `"New York"` |

#### Options

| Option | Default | Description |
| --- | --- | --- |
| `--max`, `-n` | `50` | Maximum number of results to return |
| `--delay`, `-d` | `3.0` | Base delay in seconds between page requests |
| `--periodo`, `-p` | `qualquer` | Date filter: `qualquer`, `24h`, `7d`, `30d` |
| `--output`, `-o` | stdout | Write the JSON output to a file |

#### Examples

```bash
# Basic search
python linkedin_jobs.py "software engineer" "São Paulo"

# Limit the number of results
python linkedin_jobs.py "python developer" "Remote" --max 10

# Only jobs from the last 24 hours, saved to a file
python linkedin_jobs.py "data scientist" "Brazil" --periodo 24h --output jobs.json

# Increase the delay between requests
python linkedin_jobs.py "backend developer" --delay 5
```

### Output

The tool prints a JSON array to stdout (or writes it to the file given with `--output`). Progress and error messages are written to stderr.

```json
[
  {
    "url": "https://br.linkedin.com/jobs/view/1234567890",
    "titulo": "Software Engineer",
    "empresa": "Company Name",
    "localizacao": "São Paulo, SP",
    "data_publicacao": null,
    "id_vaga": "1234567890"
  }
]
```

| Field | Description |
| --- | --- |
| `url` | Canonical job URL, with LinkedIn tracking parameters removed |
| `titulo` | Job title |
| `empresa` | Company name |
| `localizacao` | Job location |
| `data_publicacao` | Always `null`; the guest search does not expose the publication date in the JSON-LD |
| `id_vaga` | Job ID extracted from the URL |

### Programmatic usage

```python
from linkedin_jobs import search_jobs

jobs = search_jobs("software engineer", "São Paulo", max_resultados=20)
for job in jobs:
    print(job["titulo"], job["empresa"], job["localizacao"])
```

`search_jobs` accepts `keywords`, `location`, `max_resultados`, `delay` and `periodo`.

### How it works

- **Public/guest mode:** fetches LinkedIn's public job search page; no authentication is needed.
- **Pagination:** requests up to 3 pages (`pageNum` 0, 1 and 2), stopping early when there are enough results or no new jobs.
- **Deduplication:** removes repeated jobs by `id_vaga`.
- **Rate limiting:** waits `delay` plus a random 1–2 seconds between requests.
- **URL cleaning:** strips `refId`, `trackingId`, `position` and `pageNum` query parameters.
- **Full-time filter:** searches only full-time jobs (`f_WT=2`).

### Notes and limitations

- LinkedIn's guest search returns roughly 60 jobs per search. The `pageNum` parameter may return the same set of jobs, so the tool relies on deduplication to avoid repeats.
- This tool depends on LinkedIn's public HTML structure. If LinkedIn changes it, extraction may stop working.
- Use it responsibly: the delays reduce the request rate, but excessive use may get your IP temporarily blocked.
- The tool does not log in, bypass authentication, or access private data.

---

## Português (Brasil)

Ferramenta de linha de comando que busca vagas no LinkedIn e retorna os resultados em JSON. Ela usa a busca pública de vagas do LinkedIn (modo visitante) e extrai os dados do JSON-LD embutido no HTML da página. Não é necessário login nem chave de API.

### Requisitos

- Python 3.8+
- [`requests`](https://pypi.org/project/requests/)

### Instalação

```bash
git clone scrape-linkedin-jobs
cd scrape-linkedin-jobs
pip install requests
```

### Uso

```bash
python linkedin_jobs.py <palavras-chave> [localização] [opções]
```

#### Argumentos

| Argumento | Descrição |
| --- | --- |
| `palavras-chave` | Termos da busca (obrigatório), ex.: `"software engineer"` |
| `localização` | Filtro de localização (opcional), ex.: `"São Paulo"`, `"Remoto"`, `"New York"` |

#### Opções

| Opção | Padrão | Descrição |
| --- | --- | --- |
| `--max`, `-n` | `50` | Número máximo de resultados |
| `--delay`, `-d` | `3.0` | Intervalo base, em segundos, entre as requisições de página |
| `--periodo`, `-p` | `qualquer` | Filtro de data: `qualquer`, `24h`, `7d`, `30d` |
| `--output`, `-o` | stdout | Grava o JSON em um arquivo |

#### Exemplos

```bash
# Busca básica
python linkedin_jobs.py "software engineer" "São Paulo"

# Limitar o número de resultados
python linkedin_jobs.py "python developer" "Remote" --max 10

# Apenas vagas das últimas 24 horas, salvas em arquivo
python linkedin_jobs.py "data scientist" "Brazil" --periodo 24h --output vagas.json

# Aumentar o intervalo entre requisições
python linkedin_jobs.py "backend developer" --delay 5
```

### Saída

A ferramenta imprime um array JSON na saída padrão (ou grava no arquivo informado em `--output`). Mensagens de progresso e erro vão para a saída de erro (stderr).

```json
[
  {
    "url": "https://br.linkedin.com/jobs/view/1234567890",
    "titulo": "Software Engineer",
    "empresa": "Company Name",
    "localizacao": "São Paulo, SP",
    "data_publicacao": null,
    "id_vaga": "1234567890"
  }
]
```

| Campo | Descrição |
| --- | --- |
| `url` | URL canônica da vaga, sem os parâmetros de rastreamento do LinkedIn |
| `titulo` | Título da vaga |
| `empresa` | Nome da empresa |
| `localizacao` | Localização da vaga |
| `data_publicacao` | Sempre `null`; a busca de visitante não expõe a data de publicação no JSON-LD |
| `id_vaga` | ID da vaga extraído da URL |

### Uso como biblioteca

```python
from linkedin_jobs import search_jobs

jobs = search_jobs("software engineer", "São Paulo", max_resultados=20)
for job in jobs:
    print(job["titulo"], job["empresa"], job["localizacao"])
```

`search_jobs` aceita `keywords`, `location`, `max_resultados`, `delay` e `periodo`.

### Como funciona

- **Modo público/visitante:** acessa a página pública de busca de vagas do LinkedIn; não requer autenticação.
- **Paginação:** consulta até 3 páginas (`pageNum` 0, 1 e 2), parando antes se já houver resultados suficientes ou se não houver vagas novas.
- **Deduplicação:** remove vagas repetidas pelo `id_vaga`.
- **Limite de requisições:** aguarda o valor de `delay` mais um intervalo aleatório de 1–2 segundos entre as requisições.
- **Limpeza de URL:** remove os parâmetros `refId`, `trackingId`, `position` e `pageNum`.
- **Filtro de tempo integral:** busca apenas vagas de tempo integral (`f_WT=2`).

### Observações e limitações

- A busca de visitante do LinkedIn retorna cerca de 60 vagas por busca. O parâmetro `pageNum` pode devolver o mesmo conjunto de vagas, por isso a ferramenta usa deduplicação para evitar repetições.
- A ferramenta depende da estrutura HTML pública do LinkedIn. Se ela mudar, a extração pode parar de funcionar.
- Use com responsabilidade: os intervalos reduzem a taxa de requisições, mas o uso excessivo pode bloquear seu IP temporariamente.
- A ferramenta não faz login, não contorna autenticação e não acessa dados privados.
