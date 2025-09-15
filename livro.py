import sqlite3
from enum import Enum
from typing import List
from database import conectar

from database import conectar

class Categoria(Enum):
    romance = 1
    acao = 2
    ficcao = 3
    comedia = 4
    suspense = 5
    terror = 6
    outros = 99

class Status(Enum):
    ativo = 1
    inativo = 2
    excluido = 99

def adicionar_livro(livro: str, autor: str,
                    editora: str, categoria: int,
                    ano: int, disponivel: int, livro_status: int):
    with conectar() as conn:
        cursor = conn.execute(
            '''
            insert into livros (titulo, autor, editora, categoria, ano,
            disponivel, livro_status) VALUES (?, ?, ?, ?, ?, ?, ?)
            ''',
            (titulo.strip(), autor.strip(), editora.strip(),
             int(categoria), ano, int(disponivel), int(livro_status))
        )
        conn.commit()
        return cursor.lastrowid

def listar_livros() -> List[sqlite3.Row]:
        with conectar() as conn:
            cursor = conn.execute(
                '''
                SELECT * FROM livros;
                '''
                )
            return cursor.fetchall()

def buscar_livro(termo: str) -> List[sqlite3.Row]:
        like = f"%{termo.strip()}%"
        with conectar() as conn:
            cursor = conn.execute(
                '''
                SELECT * FROM livros 
                WHERE lower(titulo)  LIKE lower (?)
                OR lower(autor) LIKE lower (?)
                OR lower(editora) LIKE lower (?);
                '''
            )
            return cursor.fetchall()

def atualizar_livro(livro_id: int, titulo: str, autor: str, editora: str,
                    categoria: int, ano: int, disponivel: int) -> bool:
    with conectar() as conn:
        cursor = conn.execute(
            '''
            UPDATE livros 
            SET titulo == ?, autor = ?, editora = ?, categoria = ?, 
            ano = ?, disponivel = ?
            WHERE id = ? AND livro_status != ?
            ''',
            (titulo.strip(), autor.strip(), editora.strip(),
             int(categoria), ano, int(disponivel), livro_id, Status.EXCLUIDO.value)
        )
        conn.commit()
        return cursor.rowcount > 0

def deletar_fisico(livro_id) -> bool:
            with conectar() as conn:
                cursor = conn.execute(
                    '''
                    DELETE FROM livros WHERE id = ?,
                    ''',
                    (int(livro_id),)
                )
                conn.commit()
                return cursor.rowcount > 0

def deletar_logico(livro_id: int) -> bool:
            with conectar() as conn:
                cursor = conn.execute(
                    '''
                    UPDATE livros SET livro_status = ? WHERE id = ? 
                    AND livro_status != ?
                    ''',
                    (Status.EXCLUIDO.value, int(livro_id), Status.EXCLUIDO.value)
                     )
                conn.commit()
                return cursor.rowcount > 0
