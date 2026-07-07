-- schema.sql
-- Versão PostgreSQL mantendo o modelo do projeto original o mais fiel possível.
-- Não muda a arquitetura da aplicação: apenas adapta o DDL SQLite para PostgreSQL
-- e acrescenta objetos obrigatórios do projeto: VIEW, PROCEDURE, TRIGGER e BYTEA.

DROP VIEW IF EXISTS vw_historico_aluno CASCADE;
DROP TRIGGER IF EXISTS trg_feedback_cria_historico ON Feedback;
DROP FUNCTION IF EXISTS fn_feedback_cria_historico();
DROP PROCEDURE IF EXISTS sp_matricular_aluno_turma(INTEGER, INTEGER, VARCHAR);
DROP PROCEDURE IF EXISTS sp_excluir_aluno_cascata(INTEGER);

DROP TABLE IF EXISTS Feedback CASCADE;
DROP TABLE IF EXISTS Estudos CASCADE;
DROP TABLE IF EXISTS Historico CASCADE;
DROP TABLE IF EXISTS Aluno_Turma CASCADE;
DROP TABLE IF EXISTS Avaliacao CASCADE;
DROP TABLE IF EXISTS Curso_Disc CASCADE;
DROP TABLE IF EXISTS Conteudo CASCADE;
DROP TABLE IF EXISTS Turma CASCADE;
DROP TABLE IF EXISTS Curso CASCADE;
DROP TABLE IF EXISTS Aluno CASCADE;
DROP TABLE IF EXISTS Disciplina CASCADE;
DROP TABLE IF EXISTS Professor CASCADE;

CREATE TABLE Professor (
    cod_prof SERIAL PRIMARY KEY,
    nome VARCHAR(30) NOT NULL,
    email VARCHAR(30) UNIQUE,
    departamento VARCHAR(30)
);

CREATE TABLE Disciplina (
    cod_disc SERIAL PRIMARY KEY,
    nome VARCHAR(80) NOT NULL,
    horas INTEGER,
    departamento VARCHAR(30)
);

CREATE TABLE Turma (
    cod_turma SERIAL PRIMARY KEY,
    cod_prof INTEGER NOT NULL,
    cod_disc INTEGER NOT NULL,
    horario VARCHAR(16),
    sala VARCHAR(16),
    ementa_nome VARCHAR(100),
    ementa_pdf BYTEA,

    FOREIGN KEY (cod_prof) REFERENCES Professor(cod_prof),
    FOREIGN KEY (cod_disc) REFERENCES Disciplina(cod_disc)
);

CREATE TABLE Aluno (
    matricula INTEGER PRIMARY KEY,
    nome VARCHAR(32) NOT NULL,
    senha VARCHAR(64)
);

CREATE TABLE Curso (
    cod_curso SERIAL PRIMARY KEY,
    nome VARCHAR(32) NOT NULL,
    departamento VARCHAR(30),
    turno VARCHAR(10)
);

CREATE TABLE Curso_Disc (
    cod_curso INTEGER NOT NULL,
    cod_disc INTEGER NOT NULL,
    PRIMARY KEY (cod_curso, cod_disc),
    FOREIGN KEY (cod_curso) REFERENCES Curso(cod_curso),
    FOREIGN KEY (cod_disc) REFERENCES Disciplina(cod_disc)
);

CREATE TABLE Aluno_Turma (
    matricula INTEGER NOT NULL,
    cod_turma INTEGER NOT NULL,
    semestre VARCHAR(12),
    PRIMARY KEY (matricula, cod_turma),
    FOREIGN KEY (matricula) REFERENCES Aluno(matricula),
    FOREIGN KEY (cod_turma) REFERENCES Turma(cod_turma)
);

CREATE TABLE Avaliacao (
    cod_ava SERIAL PRIMARY KEY,
    cod_turma INTEGER NOT NULL,
    data DATE,
    titulo VARCHAR(64) NOT NULL,
    tipo VARCHAR(24),
    peso INTEGER CHECK (peso >= 0),
    FOREIGN KEY (cod_turma) REFERENCES Turma(cod_turma)
);

CREATE TABLE Conteudo (
    cod_cont SERIAL PRIMARY KEY,
    cod_turma INTEGER NOT NULL,
    matricula INTEGER NOT NULL,
    titulo VARCHAR(64) NOT NULL,
    descricao VARCHAR(204),

    FOREIGN KEY (cod_turma) REFERENCES Turma(cod_turma),
    FOREIGN KEY (matricula) REFERENCES Aluno(matricula)
);

CREATE TABLE Estudos (
    cod_est SERIAL PRIMARY KEY,
    cod_cont INTEGER NOT NULL,
    matricula INTEGER NOT NULL,
    status VARCHAR(12),
    data DATE,
    tempo INTEGER,
    FOREIGN KEY (cod_cont) REFERENCES Conteudo(cod_cont) ON DELETE RESTRICT,
    FOREIGN KEY (matricula) REFERENCES Aluno(matricula)
);

CREATE TABLE Feedback (
    cod_feed SERIAL PRIMARY KEY,
    cod_turma INTEGER NOT NULL,
    matricula INTEGER NOT NULL,
    dificuldade VARCHAR(12),
    comentario VARCHAR(204),
    nota_prof INTEGER CHECK (nota_prof IN (1,2,3,4,5)),
    FOREIGN KEY (cod_turma) REFERENCES Turma(cod_turma),
    FOREIGN KEY (matricula) REFERENCES Aluno(matricula)
);

CREATE TABLE Historico (
    matricula INTEGER NOT NULL,
    cod_turma INTEGER NOT NULL,
    faltas INTEGER CHECK (faltas >= 0),
    status VARCHAR(12),
    semestre VARCHAR(12),
    mencao VARCHAR(4),
    PRIMARY KEY (matricula, cod_turma),
    FOREIGN KEY (matricula) REFERENCES Aluno(matricula),
    FOREIGN KEY (cod_turma) REFERENCES Turma(cod_turma)
);

-- VIEW obrigatória do projeto.
CREATE VIEW vw_historico_aluno AS
SELECT
    Aluno.matricula,
    Aluno.nome AS aluno,
    Historico.semestre,
    Historico.status,
    Historico.faltas,
    Historico.mencao,
    Turma.cod_turma,
    Turma.horario,
    Turma.sala,
    Disciplina.nome AS disciplina,
    Professor.nome AS professor
FROM Historico
JOIN Aluno ON Historico.matricula = Aluno.matricula
JOIN Turma ON Historico.cod_turma = Turma.cod_turma
JOIN Disciplina ON Turma.cod_disc = Disciplina.cod_disc
JOIN Professor ON Turma.cod_prof = Professor.cod_prof;

-- TRIGGER obrigatória do projeto.
CREATE OR REPLACE FUNCTION fn_feedback_cria_historico()
RETURNS TRIGGER AS $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM Historico
        WHERE matricula = NEW.matricula
          AND cod_turma = NEW.cod_turma
    ) THEN
        INSERT INTO Historico (
            matricula,
            cod_turma,
            faltas,
            status,
            semestre
        )
        VALUES (
            NEW.matricula,
            NEW.cod_turma,
            0,
            'Concluída',
            (
                SELECT semestre
                FROM Aluno_Turma
                WHERE matricula = NEW.matricula
                  AND cod_turma = NEW.cod_turma
            )
        );
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_feedback_cria_historico
AFTER INSERT ON Feedback
FOR EACH ROW
EXECUTE FUNCTION fn_feedback_cria_historico();

-- PROCEDURE obrigatória do projeto.
CREATE OR REPLACE PROCEDURE sp_matricular_aluno_turma(
    p_matricula INTEGER,
    p_cod_turma INTEGER,
    p_semestre VARCHAR
)
LANGUAGE plpgsql
AS $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM Aluno WHERE matricula = p_matricula) THEN
        RAISE EXCEPTION 'Aluno % não encontrado.', p_matricula;
    END IF;

    IF NOT EXISTS (SELECT 1 FROM Turma WHERE cod_turma = p_cod_turma) THEN
        RAISE EXCEPTION 'Turma % não encontrada.', p_cod_turma;
    END IF;

    INSERT INTO Aluno_Turma (matricula, cod_turma, semestre)
    VALUES (p_matricula, p_cod_turma, p_semestre)
    ON CONFLICT (matricula, cod_turma)
    DO UPDATE SET semestre = EXCLUDED.semestre;
END;
$$;

CREATE OR REPLACE PROCEDURE sp_excluir_aluno_cascata(
    p_matricula INTEGER
)
LANGUAGE plpgsql
AS $$
BEGIN
    DELETE FROM Estudos WHERE matricula = p_matricula;
    DELETE FROM Conteudo WHERE matricula = p_matricula;
    DELETE FROM Feedback WHERE matricula = p_matricula;
    DELETE FROM Historico WHERE matricula = p_matricula;
    DELETE FROM Aluno_Turma WHERE matricula = p_matricula;
    DELETE FROM Aluno WHERE matricula = p_matricula;
END;
$$;