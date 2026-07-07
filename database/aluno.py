# PERSISTÊNCIA DE ALUNO

from database.connection import conectar


def inserir_aluno(matricula, nome, senha):
    conexao = conectar()

    conexao.execute("""
        INSERT INTO Aluno
        (matricula, nome, senha)
        VALUES (?, ?, ?)
    """, (matricula, nome, senha))

    conexao.commit()
    conexao.close()


def listar_alunos():
    conexao = conectar()

    alunos = conexao.execute("""
        SELECT *
        FROM Aluno
    """).fetchall()

    conexao.close()
    return alunos


def buscar_aluno(matricula):
    conexao = conectar()

    aluno = conexao.execute("""
        SELECT *
        FROM Aluno
        WHERE matricula = ?
    """, (matricula,)).fetchone()

    conexao.close()
    return aluno


def atualizar_aluno(matricula, nome, senha):
    conexao = conectar()

    conexao.execute("""
        UPDATE Aluno
        SET nome = ?, senha = ?
        WHERE matricula = ?
    """, (nome, senha, matricula))

    conexao.commit()
    conexao.close()


def excluir_aluno(matricula):
    conexao = conectar()

    conexao.execute("""
        DELETE FROM Aluno
        WHERE matricula = ?
    """, (matricula,))

    conexao.commit()
    conexao.close()


def excluir_aluno_cascata(matricula):
    """
    Mantém a função existente do projeto, mas agora delega a exclusão
    para uma PROCEDURE do PostgreSQL.
    """
    conexao = conectar()

    conexao.execute("""
        CALL sp_excluir_aluno_cascata(?)
    """, (matricula,))

    conexao.commit()
    conexao.close()


def validar_login(matricula, senha):
    conexao = conectar()

    aluno = conexao.execute("""
        SELECT *
        FROM Aluno
        WHERE matricula = ? AND senha = ?
    """, (matricula, senha)).fetchone()

    conexao.close()
    return aluno