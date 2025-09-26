from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
from datetime import datetime
from flasgger import Swagger, swag_from

DB_PATH = "anime.db"

app = Flask(__name__)
CORS(app)
swagger = Swagger(app)

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS animes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            genre TEXT,
            episodes INTEGER,
            status TEXT CHECK(status IN ('Assistindo','Completo','Dropado','Planejo Assistir')) DEFAULT 'Planejo Assistir',
            release_date TEXT,             -- ISO YYYY-MM-DD
            cover_url TEXT,
            rating_sum INTEGER DEFAULT 0,  -- soma das notas (1..5)
            rating_count INTEGER DEFAULT 0 -- quantas avaliações
        );
        """
    )
    conn.commit()
    conn.close()

def row_to_dict(row):
    d = dict(row)
    if d["rating_count"] > 0:
        d["rating_avg"] = round(d["rating_sum"] / d["rating_count"], 1)
    else:
        d["rating_avg"] = None
    return d

@app.post("/cadastrar_anime")
@swag_from({
    "tags": ["Animes"],
    "summary": "Cadastrar anime",
    "description": "Cria um novo anime.",
    "consumes": ["application/json"],
    "parameters": [{
        "in": "body",
        "name": "body",
        "schema": {
            "type": "object",
            "required": ["title"],
            "properties": {
                "title": {"type": "string", "example": "Fullmetal Alchemist: Brotherhood"},
                "genre": {"type": "string", "example": "Ação, Aventura"},
                "episodes": {"type": "integer", "example": 64},
                "status": {"type": "string", "enum": ["Assistindo","Completo","Dropado","Planejo Assistir"]},
                "release_date": {"type": "string", "example": "2009-04-05"},
                "cover_url": {"type": "string", "example": "https://.../cover.jpg"}
            }
        }
    }],
    "responses": {
        201: {"description": "Criado"},
        400: {"description": "Entrada inválida"}
    }
})

def cadastrar_anime():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify({"error": "title é obrigatório"}), 400

    genre = (data.get("genre") or "").strip()
    episodes = data.get("episodes")
    status = data.get("status") or "Planejo Assistir"
    release_date = data.get("release_date")
    cover_url = (data.get("cover_url") or "").strip()

    if release_date:
        try:
            datetime.strptime(release_date, "%Y-%m-%d")
        except ValueError:
            return jsonify({"error": "release_date deve ser YYYY-MM-DD"}), 400

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO animes(title, genre, episodes, status, release_date, cover_url)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (title, genre, episodes, status, release_date, cover_url)
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return jsonify({"id": new_id}), 201

@app.get("/buscar_anime/<int:anime_id>")
@swag_from({
    "tags": ["Animes"],
    "summary": "Buscar anime por ID",
    "parameters": [
        {
            "name": "anime_id",
            "in": "path",
            "required": True,
            "type": "integer",
            "description": "ID do anime"
        }
    ],
    "responses": {
        200: {"description": "OK"},
        404: {"description": "Não encontrado"}
    }
})

def buscar_anime(anime_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM animes WHERE id = ?", (anime_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return jsonify({"error": "anime não encontrado"}), 404
    return jsonify(row_to_dict(row))

@app.get("/buscar_animes")
@swag_from({
    "tags": ["Animes"],
    "summary": "Listar animes",
    "parameters": [
        {"name": "q", "in": "query", "type": "string", "description": "Busca por título"},
        {"name": "status", "in": "query", "type": "string",
         "enum": ["Assistindo","Completo","Dropado","Planejo Assistir"]},
        {"name": "sort", "in": "query", "type": "string", "description": "title|rating|recent"}
    ],
    "responses": {200: {"description": "OK"}}
})

def buscar_animes():
    q = (request.args.get("q") or "").strip()
    status = (request.args.get("status") or "").strip()
    sort = (request.args.get("sort") or "").strip()

    sql = "SELECT * FROM animes WHERE 1=1"
    params = []
    if q:
        sql += " AND title LIKE ?"
        params.append(f"%{q}%")
    if status:
        sql += " AND status = ?"
        params.append(status)

    if sort == "rating":
        sql += " ORDER BY CASE WHEN rating_count>0 THEN (rating_sum*1.0/rating_count) ELSE -1 END DESC, title ASC"
    elif sort == "recent":
        sql += " ORDER BY id DESC"
    else:
        sql += " ORDER BY title ASC"

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(sql, params)
    rows = [row_to_dict(r) for r in cur.fetchall()]
    conn.close()
    return jsonify(rows)

@app.delete("/deletar_anime/<int:anime_id>")
@swag_from({
    "tags": ["Animes"],
    "summary": "Deletar anime",
    "parameters": [
        {
            "name": "anime_id",
            "in": "path",
            "required": True,
            "type": "integer",
            "description": "ID do anime"
        }
    ],
    "responses": {
        200: {"description": "OK"},
        404: {"description": "Não encontrado"}
    }
})

def deletar_anime(anime_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM animes WHERE id = ?", (anime_id,))
    conn.commit()
    deleted = cur.rowcount
    conn.close()
    if deleted == 0:
        return jsonify({"error": "anime não encontrado"}), 404
    return jsonify({"ok": True})

@app.put("/atualizar_anime/<int:anime_id>")
@swag_from({
    "tags": ["Animes"],
    "summary": "Atualizar anime",
    "parameters": [
        {
            "name": "anime_id",
            "in": "path",
            "required": True,
            "type": "integer",
            "description": "ID do anime"
        },
        {
            "in": "body",
            "name": "body",
            "schema": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "genre": {"type": "string"},
                    "episodes": {"type": "integer"},
                    "status": {"type": "string", "enum": ["Assistindo","Completo","Dropado","Planejo Assistir"]},
                    "release_date": {"type": "string"},
                    "cover_url": {"type": "string"}
                }
            }
        }
    ],
    "responses": {
        200: {"description": "OK"},
        400: {"description": "Entrada inválida"},
        404: {"description": "Não encontrado"}
    }
})

def atualizar_anime(anime_id: int):
    data = request.get_json(silent=True) or {}
    fields, params = [], []
    for key in ("title","genre","episodes","status","release_date","cover_url"):
        if key in data:
            if key == "release_date" and data[key]:
                try:
                    datetime.strptime(data[key], "%Y-%m-%d")
                except ValueError:
                    return jsonify({"error": "release_date deve ser YYYY-MM-DD"}), 400
            fields.append(f"{key} = ?")
            params.append(data[key])
    if not fields:
        return jsonify({"error": "nada para atualizar"}), 400

    params.append(anime_id)
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(f"UPDATE animes SET {', '.join(fields)} WHERE id = ?", params)
    conn.commit()
    updated = cur.rowcount
    conn.close()
    if updated == 0:
        return jsonify({"error": "anime não encontrado"}), 404
    return jsonify({"ok": True})

@app.post("/avaliar_anime/<int:anime_id>")
@swag_from({
    "tags": ["Animes"],
    "summary": "Avaliar anime (1..5 estrelas)",
    "parameters": [
        {
            "name": "anime_id",
            "in": "path",
            "required": True,
            "type": "integer",
            "description": "ID do anime"
        },
        {
            "in": "body",
            "name": "body",
            "schema": {
                "type": "object",
                "required": ["stars"],
                "properties": {"stars": {"type": "integer", "minimum": 1, "maximum": 5}}
            }
        }
    ],
    "responses": {
        200: {"description": "OK"},
        400: {"description": "Inválido"},
        404: {"description": "Não encontrado"}
    }
})

def avaliar_anime(anime_id: int):
    data = request.get_json(silent=True) or {}
    stars = data.get("stars")
    try:
        stars = int(stars)
    except (TypeError, ValueError):
        return jsonify({"error": "stars deve ser inteiro 1..5"}), 400
    if stars < 1 or stars > 5:
        return jsonify({"error": "stars fora do intervalo 1..5"}), 400

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "UPDATE animes SET rating_sum = rating_sum + ?, rating_count = rating_count + 1 WHERE id = ?",
        (stars, anime_id)
    )
    conn.commit()
    if cur.rowcount == 0:
        conn.close()
        return jsonify({"error": "anime não encontrado"}), 404

    cur.execute("SELECT * FROM animes WHERE id = ?", (anime_id,))
    row = cur.fetchone()
    conn.close()
    return jsonify(row_to_dict(row))

if __name__ == "__main__":
    # Flask 3.x: inicializamos aqui
    init_db()
    app.run(debug=True)
