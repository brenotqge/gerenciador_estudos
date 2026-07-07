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
   
    conexao = conectar()

    conexao.execute("""
        UPDATE Historico
        SET faltas = ?, mencao = ?
        WHERE matricula = ? AND cod_turma = ?
    """, (faltas, mencao, matricula, cod_turma))

    conexao.commit()
    conexao.close()


def turma_esta_em_minhas_turmas(matricula, cod_turma):
 
    conexao = conectar()

    linha = conexao.execute("""
        SELECT 1
        FROM Historico
        WHERE matricula = ? AND cod_turma = ?
    """, (matricula, cod_turma)).fetchone()

    conexao.close()
    return linha is not None
