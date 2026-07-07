from database.connection import conectar


def listar_conteudos_por_aluno(matricula):
    conexao = conectar()

    conteudos = conexao.execute("""
        SELECT 
            Conteudo.cod_cont,
            Conteudo.titulo,
            Disciplina.nome AS disciplina
        FROM Conteudo
        JOIN Turma ON Conteudo.cod_turma = Turma.cod_turma
        JOIN Disciplina ON Turma.cod_disc = Disciplina.cod_disc
        WHERE Conteudo.matricula = ?
        ORDER BY Disciplina.nome, Conteudo.titulo
    """, (matricula,)).fetchall()

    conexao.close()
    return conteudos


def listar_estudos_por_aluno(matricula):
    conexao = conectar()

    estudos = conexao.execute("""
        SELECT 
            Estudos.cod_est,
            Estudos.cod_cont,
            Estudos.data,
            Estudos.status,
            Estudos.tempo,
            Conteudo.titulo AS conteudo,
            Disciplina.nome AS disciplina
        FROM Estudos
        JOIN Conteudo ON Estudos.cod_cont = Conteudo.cod_cont
        JOIN Turma ON Conteudo.cod_turma = Turma.cod_turma
        JOIN Disciplina ON Turma.cod_disc = Disciplina.cod_disc
        WHERE Estudos.matricula = ?
        ORDER BY Estudos.data DESC
    """, (matricula,)).fetchall()

    conexao.close()
    return estudos


def inserir_estudo(cod_cont, matricula, status, data, tempo):
    conexao = conectar()

    conexao.execute("""
        INSERT INTO Estudos
        (cod_cont, matricula, status, data, tempo)
        VALUES (?, ?, ?, ?, ?)
    """, (cod_cont, matricula, status, data, tempo))

    conexao.commit()
    conexao.close()


def buscar_estudo(cod_est):
    conexao = conectar()

    estudo = conexao.execute("""
        SELECT *
        FROM Estudos
        WHERE cod_est = ?
    """, (cod_est,)).fetchone()

    conexao.close()
    return estudo


def atualizar_estudo(cod_est, cod_cont, status, data, tempo):
    conexao = conectar()

    conexao.execute("""
        UPDATE Estudos
        SET cod_cont = ?, status = ?, data = ?, tempo = ?
        WHERE cod_est = ?
    """, (cod_cont, status, data, tempo, cod_est))

    conexao.commit()
    conexao.close()


def excluir_estudo(cod_est):
    conexao = conectar()

    conexao.execute("""
        DELETE FROM Estudos
        WHERE cod_est = ?
    """, (cod_est,))

    conexao.commit()
    conexao.close()
