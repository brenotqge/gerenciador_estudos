# CONEXÃO COM POSTGRESQL
# Mantém a mesma interface usada no projeto SQLite:
# conectar(), criar_banco(), inserir_dados_teste(), migrar_banco(), inicializar_banco().

import os

import psycopg2
from psycopg2.extras import RealDictCursor

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


DB_CONFIG = {
    "dbname": os.getenv("POSTGRES_DB", "gerenciador_estudos"),
    "user": os.getenv("POSTGRES_USER", "postgres"),
    "password": os.getenv("POSTGRES_PASSWORD", "postgres"),
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": os.getenv("POSTGRES_PORT", "5432"),
}


def _converter_placeholders(sql):
    """
    Converte placeholders SQLite (?) para placeholders psycopg2 (%s),
    sem alterar pontos de interrogação dentro de strings SQL.
    """
    resultado = []
    dentro_string = False
    i = 0

    while i < len(sql):
        char = sql[i]

        if char == "'":
            resultado.append(char)

            # Aspas simples escapadas em SQL: ''
            if dentro_string and i + 1 < len(sql) and sql[i + 1] == "'":
                resultado.append(sql[i + 1])
                i += 2
                continue

            dentro_string = not dentro_string
            i += 1
            continue

        if char == "?" and not dentro_string:
            resultado.append("%s")
        else:
            resultado.append(char)

        i += 1

    return "".join(resultado)


class ConexaoPostgres:
    def __init__(self):
        self._conexao = psycopg2.connect(**DB_CONFIG)

    def execute(self, sql, parametros=None):
        cursor = self._conexao.cursor(cursor_factory=RealDictCursor)
        sql_convertido = _converter_placeholders(sql)
        cursor.execute(sql_convertido, parametros)
        return cursor

    def executemany(self, sql, lista_parametros):
        cursor = self._conexao.cursor(cursor_factory=RealDictCursor)
        sql_convertido = _converter_placeholders(sql)
        cursor.executemany(sql_convertido, lista_parametros)
        return cursor

    def executescript(self, script):
        cursor = self._conexao.cursor(cursor_factory=RealDictCursor)
        cursor.execute(script)
        cursor.close()

    def commit(self):
        self._conexao.commit()

    def rollback(self):
        self._conexao.rollback()

    def close(self):
        self._conexao.close()


def conectar():
    return ConexaoPostgres()


def _tabela_existe(nome_tabela):
    conexao = conectar()

    linha = conexao.execute("""
        SELECT EXISTS (
            SELECT 1
            FROM information_schema.tables
            WHERE table_schema = 'public'
              AND table_name = ?
        ) AS existe
    """, (nome_tabela.lower(),)).fetchone()

    conexao.close()
    return bool(linha and linha["existe"])


def criar_banco():
    conexao = conectar()

    with open("schema.sql", "r", encoding="utf-8") as arquivo:
        conexao.executescript(arquivo.read())

    conexao.commit()
    conexao.close()
    print("Banco PostgreSQL criado com sucesso!")


def inserir_dados_teste():
    """
    Insere pelo menos 5 registros em cada tabela, conforme a especificação do projeto.
    Também insere um arquivo PDF binário simples em Turma.ementa_pdf.
    """
    conexao = conectar()

    conexao.executescript("""
        INSERT INTO Professor (nome, email, departamento)
        VALUES
        ('Maristela Terto', 'maristela@unb.br', 'CIC'),
        ('Marcus Vinícius Lamar', 'marcus.lamar@unb.br', 'CIC'),
        ('Fernando Chacon', 'fernando.chacon@unb.br', 'CIC'),
        ('Antônio Carlos Melo', 'antonio.carlos@unb.br', 'EST'),
        ('Irving Barreto', 'irving.barreto@unb.br', 'MAT');

        INSERT INTO Disciplina (nome, horas, departamento)
        VALUES
        ('Banco de Dados', 60, 'CIC'),
        ('Organização e Arquitetura de Computadores', 60, 'CIC'),
        ('Engenharia de Software', 60, 'CIC'),
        ('Cálculo II', 90, 'MAT'),
        ('Probabilidade e Estatística', 60, 'EST');

        INSERT INTO Curso (nome, departamento, turno)
        VALUES
        ('Ciência da Computação', 'CIC', 'Diurno'),
        ('Engenharia de Software', 'CIC', 'Noturno'),
        ('Estatística', 'EST', 'Diurno'),
        ('Engenharia da Computação', 'FT', 'Diurno'),
        ('Licenciatura em Computação', 'LIC', 'Noturno');

        INSERT INTO Aluno (matricula, nome, senha)
        VALUES
        (202600001, 'Ana Souza', '123'),
        (202600002, 'Bruno Lima', '123'),
        (202600003, 'Carla Mendes', '123'),
        (202600004, 'Diego Alves', '123'),
        (202600005, 'Eduarda Rocha', '123');

        INSERT INTO Curso_Disc (cod_curso, cod_disc)
        VALUES
        (1, 1),
        (1, 2),
        (1, 3),
        (1, 4),
        (1, 5),
        (2, 1),
        (2, 3),
        (3, 4),
        (4, 5),
        (5, 1);

        INSERT INTO Turma (cod_prof, cod_disc, horario, sala)
        VALUES
        (1, 1, 'Seg/Qua 10h', 'PAT AT-101'),
        (2, 2, 'Ter/Qui 14h', 'PAT AT-202'),
        (3, 3, 'Seg/Qua 16h', 'BSAN A1-12'),
        (4, 4, 'Ter/Qui 08h', 'ICC BT-145'),
        (5, 5, 'Sex 08h', 'EST Sala 03');

        UPDATE Turma
        SET ementa_nome = 'ementa_banco_de_dados.pdf',
            ementa_pdf = decode(
                'JVBERi0xLjQKMSAwIG9iago8PCAvVHlwZSAvQ2F0YWxvZyAvUGFnZXMgMiAwIFIgPj4KZW5kb2JqCjIgMCBvYmoKPDwgL1R5cGUgL1BhZ2VzIC9LaWRzIFszIDAgUl0gL0NvdW50IDEgPj4KZW5kb2JqCjMgMCBvYmoKPDwgL1R5cGUgL1BhZ2UgL1BhcmVudCAyIDAgUiAvTWVkaWFCb3ggWzAgMCAzMDAgMTQ0XSA+PgplbmRvYmoKeHJlZgowIDQKMDAwMDAwMDAwMCA2NTUzNSBmIAowMDAwMDAwMDA5IDAwMDAwIG4gCjAwMDAwMDAwNTggMDAwMDAgbiAKMDAwMDAwMDExNSAwMDAwMCBuIAp0cmFpbGVyCjw8IC9TaXplIDQgL1Jvb3QgMSAwIFIgPj4Kc3RhcnR4cmVmCjE5OQolJUVPRgo=',
                'base64'
            )
        WHERE cod_turma = 1;

        INSERT INTO Aluno_Turma (matricula, cod_turma, semestre)
        VALUES
        (202600001, 1, '2026.1'),
        (202600002, 2, '2026.1'),
        (202600003, 3, '2026.1'),
        (202600004, 4, '2026.1'),
        (202600005, 5, '2026.1');

        INSERT INTO Avaliacao (cod_turma, data, titulo, tipo, peso)
        VALUES
        (1, '2026-06-15', 'Prova 1', 'Prova', 30),
        (1, '2026-07-01', 'Projeto Final', 'Projeto', 40),
        (2, '2026-06-20', 'Lista Encadeada', 'Trabalho', 20),
        (3, '2026-06-25', 'Entrega do Protótipo', 'Projeto', 30),
        (4, '2026-06-18', 'Prova de Séries', 'Prova', 35);

        INSERT INTO Conteudo (cod_turma, matricula, titulo, descricao)
        VALUES
        (1, 202600001, 'Modelo Relacional', 'Revisar chaves primárias, estrangeiras e normalização.'),
        (2, 202600002, 'Pipeline de Instruções', 'Estudar caminho de dados e controle.'),
        (3, 202600003, 'Casos de Uso', 'Organizar requisitos e diagramas.'),
        (4, 202600004, 'Integrais', 'Resolver exercícios de substituição e partes.'),
        (5, 202600005, 'Distribuições', 'Revisar binomial, normal e esperança.');

        INSERT INTO Estudos (cod_cont, matricula, status, data, tempo)
        VALUES
        (1, 202600001, 'Concluído', '2026-06-01', 90),
        (2, 202600002, 'Pendente', '2026-06-02', 45),
        (3, 202600003, 'Concluído', '2026-06-03', 120),
        (4, 202600004, 'Pendente', '2026-06-04', 60),
        (5, 202600005, 'Concluído', '2026-06-05', 75);

        -- Estes INSERTs disparam a trigger trg_feedback_cria_historico,
        -- criando 5 registros em Historico.
        INSERT INTO Feedback (cod_turma, matricula, dificuldade, comentario, nota_prof)
        VALUES
        (1, 202600001, 'Média', 'Disciplina exige prática semanal.', 5),
        (2, 202600002, 'Alta', 'Conteúdo técnico e detalhado.', 4),
        (3, 202600003, 'Média', 'Projeto ajuda a entender a matéria.', 5),
        (4, 202600004, 'Alta', 'Exercícios exigem boa base.', 4),
        (5, 202600005, 'Baixa', 'Aulas bem organizadas.', 5);

        UPDATE Historico
        SET mencao = CASE
            WHEN matricula = 202600001 THEN 'SS'
            WHEN matricula = 202600002 THEN 'MS'
            WHEN matricula = 202600003 THEN 'SS'
            WHEN matricula = 202600004 THEN 'MM'
            WHEN matricula = 202600005 THEN 'MS'
        END;
    """)

    conexao.commit()
    conexao.close()
    print("Dados-base inseridos com sucesso!")


def migrar_banco():
    """
    Mantida por compatibilidade com o projeto original.
    No PostgreSQL, o schema.sql já cria a estrutura final.
    """
    print("Migração PostgreSQL: estrutura controlada pelo schema.sql.")


def inicializar_banco():
    if _tabela_existe("Aluno"):
        print("Banco PostgreSQL já existe.")
        migrar_banco()
        return

    criar_banco()
    inserir_dados_teste()
    migrar_banco()
    print("Banco inicializado com sucesso!")


if __name__ == "__main__":
    criar_banco()
    inserir_dados_teste()
    migrar_banco()