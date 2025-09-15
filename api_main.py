import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

import livro

app = FastAPI(title="Sistema de Biblioteca", version="1.0.0")

class Livro(BaseModel):
    id_livro: Optional[int] = None
    nome: str
    autor: str
    editora: str
    categoria: str
    ano: int
    disponivel: bool = True
    status_livro: int = 1


class LivroCreate(BaseModel):
    nome: str
    autor: str
    editora: str
    categoria: str
    ano: int
    disponivel: bool = True
    status_livro: int = 1

class LivroUpdate(BaseModel):
    nome: Optional[str] = None
    autor: Optional[str] = None
    editora: Optional[str] = None
    categoria: Optional[str] = None
    ano: Optional[int] = None
    disponivel: Optional[bool] = True
    status_livro: Optional[int] = None

def get_db():
    conexao = sqlite3.connect("biblioteca.db")
    conexao.row_factory = sqlite3.Row
    cursor = conexao.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS livros (
    id_livro INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    autor TEXT NOT NULL,
    editora TEXT NOT NULL,
    categoria TEXT NOT NULL,
    ano  INTEGER NOT NULL,
    disponivel BOOLEAN DEFAULT TRUE,
    status_livro INTEGER DEFAULT 1
    )
    '''
    )
    conexao.commit()
    return conexao
    conexao.close()

#Rotas da API
@app.get("/")
def root():
    return {"message": "API da Biblioteca", "version": "1.0.0"}

@app.get("/livros")
def listar_livros(apenas_ativos: bool = True):
    conexao = get_db()
    cursor = conexao.cursor()

    if apenas_ativos:
        cursor.execute('''
        SELECT * FROM livros WHERE status_livro = 1
        ''')
    else:
        cursor.execute('''
        SELECT * FROM livros
            ''')

    livros = cursor.fetchall()
    conexao.close()

    return {"livros": [dict(livro) for livro in livros]}

@app.get("/livros/{livro_id}")
def obter_livro(livro_id: int):
    conexao = get_db()
    cursor = conexao.cursor()
    cursor.execute('''
    SELECT * FROM livros WHERE id_livro = ?
        ''',(livro_id,))
    livro = cursor.fetchone()
    conexao.close()

    if not livro:
        raise HTTPException(status_code=404, detail="Livro não encontrado")
    return dict(livro)

@app.post("/livros")
def criar_livro(livro: LivroCreate):
    conexao = get_db()
    cursor = conexao.cursor()

    cursor.execute('''
    INSERT INTO livros (nome, autor, editora, categoria, ano, disponivel, staus_livro)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (livro.nome, livro.autor, livro.editora, livro.categoria,livro.ano, livro.disponivel, livro.status_livro))

    livro_id = cursor.lastrowid
    conexao.commit()
    conexao.close()

    return {"message": "Livro criado com sucesso!", "id_livro": livro_id}


@app.put("/livros/{livro_id")
def atualizar_livro(livro_id: int, livro_update: LivroUpdate):
    conexao = get_db()
    cursor = conexao.cursor()

    cursor.execute('''
    SELECT * FROM livros WHERE id_livro = ?
        ''', (livro_id,))
    if not cursor.fetchone():
        conexao.close()
        raise HTTPException(status_code=404, detail="Livro não encontrado")

    campos_update = []
    valores = []

    if livro_update.nome is not None:
        campos_update.append("nome=?")
        valores.append(livro_update.nome)
    if livro_update.autor is not None:
        campos_update.append("autor=?")
        valores.append(livro_update.autor)
    if livro_update.editora is not None:
        campos_update.append("editora=?")
        valores.append(livro_update.editora)
    if livro_update.categoria is not None:
        campos_update.append("categoria=?")
        valores.append(livro_update.categoria)
    if livro_update.ano is not None:
        campos_update.append("ano=?")
        valores.append(livro_update.ano)
    if livro_update.disponivel is not None:
        campos_update.append("disponivel=?")
        valores.append(livro_update.disponivel)
    if livro_update.status_livro is not None:
        campos_update.append("status_livro=?")
        valores.append(livro_update.status_livro)
        
        if not campos_update:
            conexao.close()
            raise
        HTTPException(status_code=400,
                      detail="Nenhum campo fornecido para atualização")
        
        valores.append(livro_id)
        query = f"UPDATE livros SET {','.join(campos_update)} WHERE id_livro = ?"
        cursor.execute(query, valores)
        conexao.commit()
        conexao.close()
        
        return {"message": "Livro atualizado com sucesso!"}
    
@app.delete("/livros/{livro_id}")
def deletar_livro(livro_id: int, fisico: bool = False):
        '''Deleta um livro (lógico por padrão,
        físico se especificado)'''
        conexao = get_db()
        cursor = conexao.cursor()
        
        cursor.execute('''
        SELECT * FROM livros WHERE id_livro = ?
        ''', (livro_id,))
        
        if not cursor.fetchone():
            conexao.close()
            raise 
        HTTPException(status_code=400,
                      detail="Livro não encontrado")
        
        if fisico:
            cursor.execute('''
            DELETE FROM livros WHERE id_livro = ?
                ''',(livro_id,))
            message = "livro deletado fisicamente"
        else: 
            cursor.execute('''
            UPDATE livros SET status_livro = ? WHERE id_livro = ?
            ''',(livro_id,))
            
            message = "Livro marcado como inativo"
            
            conexao.commit()
            conexao.close()
            return {"message": message}
@app.get("/livros/buscar/{termo}")
def buscar_livro(termo: str):
        conexao = get_db()
        cursor = conexao.cursor()

        cursor.execute('''
        SELECT * FROM livros WHERE (nome LIKE ? OR autor LIKE ? OR editora LIKE ?)
        AND status_livro = 1
        ''', (f"%{termo}%", f"%{termo}",f"%{termo}%"))

        livros = cursor.fetchall()
        conexao.close()

        return {"livros": [dict(livro) for livro in livros], "total": len(livros)}









