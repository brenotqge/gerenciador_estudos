-- scripts/verificar_requisitos.sql
-- Execute no psql conectado ao banco gerenciador_estudos.

SELECT 'Professor' AS tabela, COUNT(*) AS registros FROM Professor
UNION ALL SELECT 'Disciplina', COUNT(*) FROM Disciplina
UNION ALL SELECT 'Turma', COUNT(*) FROM Turma
UNION ALL SELECT 'Aluno', COUNT(*) FROM Aluno
UNION ALL SELECT 'Curso', COUNT(*) FROM Curso
UNION ALL SELECT 'Curso_Disc', COUNT(*) FROM Curso_Disc
UNION ALL SELECT 'Aluno_Turma', COUNT(*) FROM Aluno_Turma
UNION ALL SELECT 'Avaliacao', COUNT(*) FROM Avaliacao
UNION ALL SELECT 'Conteudo', COUNT(*) FROM Conteudo
UNION ALL SELECT 'Estudos', COUNT(*) FROM Estudos
UNION ALL SELECT 'Feedback', COUNT(*) FROM Feedback
UNION ALL SELECT 'Historico', COUNT(*) FROM Historico
ORDER BY tabela;

SELECT * FROM vw_historico_aluno;

SELECT
    cod_turma,
    ementa_nome,
    CASE
        WHEN ementa_pdf IS NULL THEN 'sem binário'
        ELSE 'com binário'
    END AS status_binario,
    octet_length(ementa_pdf) AS tamanho_bytes
FROM Turma
WHERE ementa_pdf IS NOT NULL;