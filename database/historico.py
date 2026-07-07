from database.connection import conectar


def listar_historico_por_aluno(matricula):
    conexao = conectar()

    historico = conexao.execute("""
        SELECT
            semestre,
            status,
            faltas,
            mencao,
            cod_turma,
            horario,
            sala,
            disciplina,
            professor
        FROM vw_historico_aluno
        WHERE matricula = ?
        ORDER BY semestre DESC, disciplina
    """, (matricula,)).fetchall()

    conexao.close()
    return historico


def atualizar_historico(matricula, cod_turma, faltas, mencao):
    """
    Atualiza faltas e menção juntas (mesma linha de Historico).
    Substitui a antiga atualizar_faltas_historico, que só cuidava
    das faltas.
    """
    conexao = conectar()

    conexao.execute("""
        UPDATE Historico
        SET faltas = ?, mencao = ?
        WHERE matricula = ? AND cod_turma = ?
    """, (faltas, mencao, matricula, cod_turma))

    conexao.commit()
    conexao.close()


def turma_esta_em_minhas_turmas(matricula, cod_turma):
    """
    Verifica se já existe registro de Historico para esta matrícula
    e turma. Note que, no modelo atual, 'Minhas Turmas' vive em
    Aluno_Turma e é independente do Historico: o aluno pode estar
    matriculado (Aluno_Turma) sem ainda ter Historico, porque o
    Historico só é criado pela trigger do banco quando o aluno
    cadastra um Feedback para a turma.
    """
    conexao = conectar()

    linha = conexao.execute("""
        SELECT 1
        FROM Historico
        WHERE matricula = ? AND cod_turma = ?
    """, (matricula, cod_turma)).fetchone()

    conexao.close()
    return linha is not None
