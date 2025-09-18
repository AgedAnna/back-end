# Backend — Anime Tracker (Flask + SQLite + Swagger)

> **MVP da disciplina – Desenvolvimento Full Stack Básico**  
> Tema: _Anime Tracker_ — catálogo pessoal de animes com avaliação por estrelas (1–5).

---

## 🎯 Objetivo

Fornecer uma API REST simples para cadastro, listagem, busca, atualização, exclusão e **avaliação por estrelas** de animes. A API usa **Flask**, **SQLite** e **Swagger (flasgger)** para documentação.

---

## 🧠 Como este backend atende às _key constraints_ (Roy Fielding)

- **Separação de responsabilidades**: Backend serve dados/negócio; frontend consome via `fetch`.
- **Uniformidade de interfaces**: Rotas REST, recursos bem definidos, uso consistente de métodos HTTP.
- **Sistemas em camadas**: Camada web (Flask) → persistência (SQLite); CORS habilita acesso do front.
- **Ausência de estado (stateless)**: Cada requisição contém tudo que precisa (sem sessão de servidor).
- **Código sob demanda (opcional)**: Não usamos aqui (mas você poderia expor scripts estáticos no futuro).

---

## 📦 Tech stack

- Python 3.9+
- Flask 3.x
- flasgger (Swagger UI em `/apidocs`)
- SQLite (arquivo `anime.db` local)

---

## 📁 Estrutura sugerida do repositório

```
backend-mvp-anime/
├─ app.py
├─ requirements.txt
├─ anime.db           # criado automaticamente no primeiro run
└─ README.md
```

---

## 🚀 Execução (passo a passo)

### 1) Criar e ativar o ambiente virtual

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux (bash/zsh):**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2) Instalar dependências

```bash
pip install -r requirements.txt
```

### 3) Rodar a API

```bash
python app.py
```

A API iniciará em: **http://127.0.0.1:5000**  
Swagger (UI da documentação): **http://127.0.0.1:5000/apidocs/**

> O banco **SQLite** (`anime.db`) é criado e migrado automaticamente no primeiro request.

---

## 🔐 CORS

O CORS está habilitado para permitir que o **frontend** abra `index.html` diretamente do navegador e consuma a API em `http://127.0.0.1:5000`.

---

## 🔗 Endpoints principais

### POST `/cadastrar_anime`

Cria um anime.

```json
{
  "title": "Fullmetal Alchemist: Brotherhood",
  "genre": "Ação, Aventura",
  "episodes": 64,
  "status": "Planejo Assistir",
  "release_date": "2009-04-05",
  "cover_url": "https://.../cover.jpg"
}
```

**Responses:**

- `201 Created` → `{"id": 1}`
- `400 Bad Request` (ex.: title vazio, data inválida)

---

### GET `/buscar_anime/<id>`

Busca por ID.  
**Responses:**

- `200 OK` → objeto do anime
- `404 Not Found`

---

### GET `/buscar_animes`

Lista com filtros/ordenação:

- Query params opcionais:
  - `q` (busca por título, `LIKE`)
  - `status` (_Assistindo_, _Completo_, _Dropado_, _Planejo Assistir_)
  - `sort`: `title` (default) | `rating` | `recent`

**Exemplos:**

```
/buscar_animes
/buscar_animes?q=one
/buscar_animes?status=Assistindo&sort=rating
```

---

### DELETE `/deletar_anime/<id>`

Remove um anime.  
**Responses:**

- `200 OK` → `{"ok": true}`
- `404 Not Found`

---

### PUT `/atualizar_anime/<id>`

Atualiza campos.

```json
{
  "status": "Completo",
  "episodes": 64
}
```

**Responses:**

- `200 OK` → `{"ok": true}`
- `400 Bad Request` (sem campos para update ou data inválida)
- `404 Not Found`

---

### POST `/avaliar_anime/<id>`

Avalia com 1..5 estrelas.

```json
{ "stars": 5 }
```

**Responses:**

- `200 OK` → retorna o anime com `rating_avg` e `rating_count` atualizados
- `400 Bad Request` (valor fora de 1..5)
- `404 Not Found`

---

## 🧪 Teste rápido (curl)

```bash
# Criar
curl -X POST http://127.0.0.1:5000/cadastrar_anime \
  -H "Content-Type: application/json" \
  -d '{"title":"One Piece","genre":"Aventura","episodes":1100,"status":"Assistindo"}'

# Listar
curl http://127.0.0.1:5000/buscar_animes

# Avaliar
curl -X POST http://127.0.0.1:5000/avaliar_anime/1 \
  -H "Content-Type: application/json" \
  -d '{"stars": 5}'

# Atualizar
curl -X PUT http://127.0.0.1:5000/atualizar_anime/1 \
  -H "Content-Type: application/json" \
  -d '{"status": "Completo"}'

# Deletar
curl -X DELETE http://127.0.0.1:5000/deletar_anime/1
```

---

## 🛠️ Dicas & Erros comuns

- **`ModuleNotFoundError`**: verifique se ativou o ambiente virtual e instalou `requirements.txt`.
- **CORS** ao abrir `index.html` direto: a API já está com `flask-cors`; mantenha a URL padrão `http://127.0.0.1:5000` no front.
- **`release_date` inválida**: formato ISO `YYYY-MM-DD`.
- Banco **não persiste**? Confirme permissões de escrita na pasta ou o caminho do `anime.db`.

---

## 📜 Licença

Anna Betryz Lima de Araújo
