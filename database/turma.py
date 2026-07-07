from database.connection import conectar


def listar_turmas_disponiveis(matricula):
    conexao = conectar()

    turmas = conexao.execute("""
        SELECT
            Turma.cod_turma,
            Disciplina.nome AS disciplina,
            Disciplina.departamento AS departamento,
            Professor.nome AS professor,
            Turma.horario,
            Turma.sala
        FROM Turma
        JOIN Disciplina ON Turma.cod_disc = Disciplina.cod_disc
        JOIN Professor ON Turma.cod_prof = Professor.cod_prof
        WHERE Turma.cod_turma NOT IN (
            SELECT cod_turma
            FROM Aluno_Turma
            WHERE matricula = ?
        )
        ORDER BY Disciplina.nome
    """, (matricula,)).fetchall()

    conexao.close()
    return turmas


def listar_turmas_do_aluno(matricula):
    conexao = conectar()

    turmas = conexao.execute("""
        SELECT
            Aluno_Turma.semestre,
            COALESCE(Historico.status, 'Matriculado') AS status,
            COALESCE(Historico.faltas, 0) AS faltas,
            CASE
                WHEN Historico.cod_turma IS NULL THEN 0
                ELSE 1
            END AS tem_historico,
            Turma.cod_turma,
            Turma.ementa_nome,
            Disciplina.nome AS disciplina,
            Professor.nome AS professor,
            Turma.horario,
            Turma.sala
        FROM Aluno_Turma
        JOIN Turma ON Aluno_Turma.cod_turma = Turma.cod_turma
        JOIN Disciplina ON Turma.cod_disc = Disciplina.cod_disc
        JOIN Professor ON Turma.cod_prof = Professor.cod_prof
        LEFT JOIN Historico
            ON Historico.matricula = Aluno_Turma.matricula
           AND Historico.cod_turma = Aluno_Turma.cod_turma
        WHERE Aluno_Turma.matricula = ?
        ORDER BY Disciplina.nome
    """, (matricula,)).fetchall()

    conexao.close()
    return turmas


def matricular_aluno_turma(matricula, cod_turma, semestre):
    """
    Mantém a função existente, mas agora usa a procedure do PostgreSQL.
    A procedure valida Aluno e Turma antes de inserir em Aluno_Turma.
    """
    conexao = conectar()

    conexao.execute("""
        CALL sp_matricular_aluno_turma(?, ?, ?)
    """, (matricula, cod_turma, semestre))

    conexao.commit()
    conexao.close()


def remover_turma_aluno(matricula, cod_turma):
    conexao = conectar()

    conexao.execute("""
        DELETE FROM Aluno_Turma
        WHERE matricula = ? AND cod_turma = ?
    """, (matricula, cod_turma))

    conexao.commit()
    conexao.close()


def atualizar_status_turma(matricula, cod_turma, status):
    conexao = conectar()

    conexao.execute("""
        UPDATE Historico
        SET status = ?
        WHERE matricula = ? AND cod_turma = ?
    """, (status, matricula, cod_turma))

    conexao.commit()
    conexao.close()


def salvar_ementa_turma(cod_turma, nome_arquivo, arquivo_bytes):
    conexao = conectar()

    conexao.execute("""
        UPDATE Turma
        SET ementa_nome = ?, ementa_pdf = ?
        WHERE cod_turma = ?
    """, (nome_arquivo, arquivo_bytes, cod_turma))

    conexao.commit()
    conexao.close()


def buscar_ementa_turma(cod_turma):
    conexao = conectar()

    ementa = conexao.execute("""
        SELECT ementa_nome, ementa_pdf
        FROM Turma
        WHERE cod_turma = ?
    """, (cod_turma,)).fetchone()

    conexao.close()

    if ementa and ementa.get("ementa_pdf") is not None:
        ementa["ementa_pdf"] = bytes(ementa["ementa_pdf"])

    return ementa


def apagar_ementa_turma(cod_turma):
    conexao = conectar()

    conexao.execute("""
        UPDATE Turma
        SET ementa_nome = NULL,
            ementa_pdf = NULL
        WHERE cod_turma = ?
    """, (cod_turma,))

    conexao.commit()
    conexao.close()