from database.connection import conectar


def listar_disciplinas_usadas_pelo_aluno(matricula):
    """
    Antes esta função olhava para a tabela Conteudo (só disciplinas
    em que o aluno tinha cadastrado algum conteúdo). Agora ela usa
    Aluno_Turma, que é a tabela que representa a matrícula do aluno
    ("Minhas Turmas") — assim só aparecem disciplinas das turmas em
    que o aluno está de fato matriculado, sem depender de já existir
    Historico (que só nasce depois de um Feedback).
    """
    conexao = conectar()

    disciplinas = conexao.execute("""
        SELECT DISTINCT
            Disciplina.cod_disc,
            Disciplina.nome
        FROM Aluno_Turma
        JOIN Turma ON Aluno_Turma.cod_turma = Turma.cod_turma
        JOIN Disciplina ON Turma.cod_disc = Disciplina.cod_disc
        WHERE Aluno_Turma.matricula = ?
        ORDER BY Disciplina.nome
    """, (matricula,)).fetchall()

    conexao.close()
    return disciplinas


def listar_avaliacoes_por_disciplina(cod_disc):
    conexao = conectar()

    avaliacoes = conexao.execute("""
        SELECT
            Avaliacao.cod_ava,
            Avaliacao.titulo,
            Avaliacao.tipo,
            Avaliacao.data,
            Avaliacao.peso,
            Disciplina.nome AS disciplina,
            Professor.nome AS professor
        FROM Avaliacao
        JOIN Turma ON Avaliacao.cod_turma = Turma.cod_turma
        JOIN Disciplina ON Turma.cod_disc = Disciplina.cod_disc
        JOIN Professor ON Turma.cod_prof = Professor.cod_prof
        WHERE Disciplina.cod_disc = ?
        ORDER BY Avaliacao.data
    """, (cod_disc,)).fetchall()

    conexao.close()
    return avaliacoes
