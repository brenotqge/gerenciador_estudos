from database.connection import conectar


def listar_turmas():
    conexao = conectar()

    turmas = conexao.execute("""
        SELECT
            Turma.cod_turma,
            Disciplina.nome AS disciplina,
            Professor.nome AS professor
        FROM Turma
        JOIN Disciplina ON Turma.cod_disc = Disciplina.cod_disc
        JOIN Professor ON Turma.cod_prof = Professor.cod_prof
        ORDER BY Disciplina.nome
    """).fetchall()

    conexao.close()
    return turmas


def listar_turmas_matriculadas(matricula):
    """
    Só as turmas em que o aluno está matriculado (presentes em
    Aluno_Turma / "Minhas Turmas"), para restringir o formulário de
    feedback — o aluno só pode avaliar disciplinas que está cursando.

    Importante: esta função NÃO pode olhar para Historico, porque o
    Historico só passa a existir depois que o aluno cadastra o
    Feedback (a trigger no banco cria o registro). Se ela dependesse
    de Historico, a turma nunca apareceria aqui para o primeiro
    feedback ser cadastrado.
    """
    conexao = conectar()

    turmas = conexao.execute("""
        SELECT DISTINCT
            Turma.cod_turma,
            Disciplina.nome AS disciplina,
            Professor.nome AS professor
        FROM Aluno_Turma
        JOIN Turma ON Aluno_Turma.cod_turma = Turma.cod_turma
        JOIN Disciplina ON Turma.cod_disc = Disciplina.cod_disc
        JOIN Professor ON Turma.cod_prof = Professor.cod_prof
        WHERE Aluno_Turma.matricula = ?
        ORDER BY Disciplina.nome
    """, (matricula,)).fetchall()

    conexao.close()
    return turmas


def listar_feedbacks_por_aluno(matricula):
    conexao = conectar()

    feedbacks = conexao.execute("""
        SELECT
            Feedback.cod_feed,
            Feedback.cod_turma,
            Feedback.dificuldade,
            Feedback.comentario,
            Feedback.nota_prof,
            Disciplina.nome AS disciplina,
            Professor.nome AS professor
        FROM Feedback
        JOIN Turma ON Feedback.cod_turma = Turma.cod_turma
        JOIN Disciplina ON Turma.cod_disc = Disciplina.cod_disc
        JOIN Professor ON Turma.cod_prof = Professor.cod_prof
        WHERE Feedback.matricula = ?
        ORDER BY Feedback.cod_feed DESC
    """, (matricula,)).fetchall()

    conexao.close()
    return feedbacks


def inserir_feedback(cod_turma, matricula, dificuldade, comentario, nota_prof):
    conexao = conectar()

    conexao.execute("""
        INSERT INTO Feedback
        (cod_turma, matricula, dificuldade, comentario, nota_prof)
        VALUES (?, ?, ?, ?, ?)
    """, (cod_turma, matricula, dificuldade, comentario, nota_prof))

    conexao.commit()
    conexao.close()


def atualizar_feedback(cod_feed, cod_turma, dificuldade, comentario, nota_prof):
    conexao = conectar()

    conexao.execute("""
        UPDATE Feedback
        SET cod_turma = ?, dificuldade = ?, comentario = ?, nota_prof = ?
        WHERE cod_feed = ?
    """, (cod_turma, dificuldade, comentario, nota_prof, cod_feed))

    conexao.commit()
    conexao.close()


def excluir_feedback(cod_feed):
    conexao = conectar()

    conexao.execute("""
        DELETE FROM Feedback
        WHERE cod_feed = ?
    """, (cod_feed,))

    conexao.commit()
    conexao.close()
