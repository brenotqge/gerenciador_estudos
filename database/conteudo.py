import psycopg2
from database.connection import conectar


def listar_conteudos_por_aluno(matricula):
    conexao = conectar()

    conteudos = conexao.execute("""
        SELECT
            Conteudo.cod_cont,
            Conteudo.titulo,
            Conteudo.descricao,
            Turma.cod_turma,
            Disciplina.nome AS disciplina,
            Professor.nome AS professor,
            Turma.horario
        FROM Conteudo
        JOIN Turma ON Conteudo.cod_turma = Turma.cod_turma
        JOIN Disciplina ON Turma.cod_disc = Disciplina.cod_disc
        JOIN Professor ON Turma.cod_prof = Professor.cod_prof
        WHERE Conteudo.matricula = ?
        ORDER BY Disciplina.nome, Conteudo.titulo
    """, (matricula,)).fetchall()

    conexao.close()
    return conteudos


def inserir_conteudo(cod_turma, matricula, titulo, descricao):
    conexao = conectar()

    conexao.execute("""
        INSERT INTO Conteudo
        (cod_turma, matricula, titulo, descricao)
        VALUES (?, ?, ?, ?)
    """, (cod_turma, matricula, titulo, descricao))

    conexao.commit()
    conexao.close()


def atualizar_conteudo(cod_cont, cod_turma, titulo, descricao):
    conexao = conectar()

    conexao.execute("""
        UPDATE Conteudo
        SET cod_turma = ?, titulo = ?, descricao = ?
        WHERE cod_cont = ?
    """, (cod_turma, titulo, descricao, cod_cont))

    conexao.commit()
    conexao.close()


def excluir_conteudo(cod_cont):
    conexao = conectar()

    try:
        conexao.execute("""
            DELETE FROM Conteudo
            WHERE cod_cont = ?
        """, (cod_cont,))

        conexao.commit()

    except psycopg2.IntegrityError:
        conexao.rollback()
        raise ValueError(
            "Não é possível excluir este conteúdo porque existem estudos vinculados a ele. "
            "Exclua primeiro os estudos relacionados e depois tente apagar o conteúdo novamente."
        )

    finally:
        conexao.close()


def listar_turmas_do_aluno(matricula):
    conexao = conectar()

    turmas = conexao.execute("""
        SELECT
            Turma.cod_turma,
            Disciplina.nome AS disciplina,
            Professor.nome AS professor,
            Turma.horario,
            Turma.sala
        FROM Aluno_Turma
        JOIN Turma ON Aluno_Turma.cod_turma = Turma.cod_turma
        JOIN Disciplina ON Turma.cod_disc = Disciplina.cod_disc
        JOIN Professor ON Turma.cod_prof = Professor.cod_prof
        WHERE Aluno_Turma.matricula = ?
        ORDER BY Disciplina.nome
    """, (matricula,)).fetchall()

    conexao.close()
    return turmas