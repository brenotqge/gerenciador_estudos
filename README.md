# Gerenciador de Estudos

Sistema web desenvolvido para a disciplina de **Banco de Dados**. O objetivo do projeto é permitir que um aluno organize sua vida acadêmica em torno de turmas, conteúdos, sessões de estudo, avaliações, feedbacks e histórico.

O sistema foi construído com **Python**, **Flask** e **PostgreSQL**, utilizando uma estrutura simples de aplicação web com camada de persistência separada, templates HTML e arquivo SQL para criação do banco.

---

## Ideia geral do projeto

O projeto simula um sistema acadêmico de apoio aos estudos. O aluno pode se cadastrar, fazer login, matricular-se em turmas, cadastrar conteúdos estudados, registrar sessões de estudo, consultar avaliações, enviar feedbacks e acompanhar seu histórico.

A lógica principal é:

1. O aluno se cadastra no sistema.
2. O aluno se matricula em uma turma.
3. A matrícula é registrada na tabela `Aluno_Turma`.
4. O aluno pode cadastrar conteúdos e estudos relacionados às turmas em que está matriculado.
5. Quando o aluno cria um feedback para uma turma, uma **trigger** cria automaticamente o registro correspondente na tabela `Historico`.
6. O histórico é consultado por meio de uma **view**.
7. A ementa da turma pode ser armazenada como arquivo binário no banco, usando o campo `ementa_pdf` do tipo `BYTEA`.
8. Algumas operações que envolvem mais de uma tabela são executadas por **procedures** no PostgreSQL.

---

## Tecnologias utilizadas

* Python 3
* Flask
* PostgreSQL
* psycopg2
* python-dotenv
* HTML
* CSS
* Jinja2

---

## Estrutura das pastas

```text
gerenciador_estudos/
│
├── app.py
├── schema.sql
├── requirements.txt
├── .env.example
├── README.md
│
├── database/
│   ├── __init__.py
│   ├── connection.py
│   ├── aluno.py
│   ├── turma.py
│   ├── conteudo.py
│   ├── estudos.py
│   ├── feedback.py
│   ├── avaliacao.py
│   └── historico.py
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── cadastro.html
│   ├── home.html
│   ├── alunos.html
│   ├── turma.html
│   ├── conteudos.html
│   ├── estudos.html
│   ├── avaliacoes.html
│   ├── feedback.html
│   └── historico.html
│
├── static/
│   └── style.css
│
└── scripts/
    └── verificar_requisitos.sql
```

---

## Arquivos principais

### `app.py`

Arquivo principal da aplicação Flask. Nele ficam as rotas do sistema, como login, cadastro, turmas, conteúdos, estudos, feedback, avaliações e histórico.

Exemplos de rotas:

* `/` — tela de login;
* `/cadastro` — cadastro de aluno;
* `/home` — tela inicial após login;
* `/turmas` — matrícula e gerenciamento das turmas do aluno;
* `/conteudos` — CRUD de conteúdos;
* `/estudos` — CRUD de estudos;
* `/feedback` — CRUD de feedbacks;
* `/avaliacoes` — consulta de avaliações;
* `/historico` — consulta do histórico acadêmico.

### `schema.sql`

Arquivo SQL responsável por criar a estrutura do banco de dados. Ele contém:

* criação das tabelas;
* chaves primárias;
* chaves estrangeiras;
* restrições `CHECK`;
* tabelas associativas;
* view `vw_historico_aluno`;
* trigger `trg_feedback_cria_historico`;
* procedures do PostgreSQL;
* campo `BYTEA` para armazenar a ementa da turma.

### Pasta `database/`

Contém a camada de persistência do sistema. Essa camada separa as operações de banco de dados das rotas Flask.

* `connection.py` — cria a conexão com o PostgreSQL, inicializa o banco e insere dados-base.
* `aluno.py` — funções de cadastro, login, busca e exclusão de aluno.
* `turma.py` — funções de matrícula, remoção de turma, status e ementa em `BYTEA`.
* `conteudo.py` — funções do CRUD de conteúdos.
* `estudos.py` — funções do CRUD de estudos.
* `feedback.py` — funções do CRUD de feedbacks.
* `avaliacao.py` — funções para consulta de avaliações.
* `historico.py` — funções para consulta e atualização do histórico.

### Pasta `templates/`

Contém as páginas HTML renderizadas pelo Flask. Os arquivos usam Jinja2 para exibir dados vindos do banco.

### Pasta `static/`

Contém os arquivos estáticos do projeto, como o CSS usado na interface.

---

## Conceitos de Banco de Dados contemplados

O projeto utiliza os principais conceitos cobrados na disciplina:

* criação de tabelas relacionais;
* chaves primárias (`PRIMARY KEY`);
* geração automática de chave primária com `SERIAL`;
* chaves estrangeiras (`FOREIGN KEY`);
* tabelas associativas;
* relacionamento entre entidades;
* integridade referencial;
* restrições `CHECK`;
* CRUD em tabelas relacionadas;
* view;
* procedure;
* trigger;
* armazenamento de arquivo binário com `BYTEA`.

---

## Como rodar o projeto pela primeira vez

### 1. Baixar ou clonar o repositório

Se estiver usando Git:

```bash
git clone <URL_DO_REPOSITORIO>
```

Depois, entre na pasta do projeto:

```bash
cd gerenciador_estudos
```

Importante: execute os comandos dentro da pasta onde estão os arquivos `app.py` e `schema.sql`.

---

### 2. Criar o banco no PostgreSQL

Crie um banco de dados chamado:

```text
gerenciador_estudos
```

Exemplo pelo terminal do PostgreSQL:

```sql
CREATE DATABASE gerenciador_estudos;
```

Também é possível criar o banco pelo pgAdmin.

---

### 3. Configurar as variáveis de ambiente

Copie o arquivo de exemplo:

```bash
copy .env.example .env
```

No macOS ou Linux:

```bash
cp .env.example .env
```

Depois, ajuste o arquivo `.env` conforme a configuração local do PostgreSQL:

```text
POSTGRES_DB=gerenciador_estudos
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

---

### 4. Instalar as dependências

```bash
pip install -r requirements.txt
```

---

### 5. Executar a aplicação

No Windows:

```bash
python app.py
```

No macOS ou Linux:

```bash
python3 app.py
```

Ao executar o projeto pela primeira vez, o sistema cria as tabelas no PostgreSQL com base no arquivo `schema.sql` e insere os dados-base.

---

### 6. Abrir no navegador

Depois que o Flask iniciar, acesse:

```text
http://127.0.0.1:5000
```

A página inicial será a tela de login.

---

## Primeiro acesso ao sistema

O primeiro passo é cadastrar um aluno.

Na tela inicial:

1. Clique em **Cadastrar novo aluno**.
2. Informe matrícula, nome e senha.
3. Volte para a tela de login.
4. Faça login com a matrícula e senha cadastradas.

Após o login, o aluno poderá acessar as funcionalidades do sistema.

---

## Como reiniciar o banco de dados

Se quiser apagar todos os dados e criar o banco do zero, recrie o banco no PostgreSQL:

```sql
DROP DATABASE gerenciador_estudos;
CREATE DATABASE gerenciador_estudos;
```

Depois rode novamente:

```bash
python app.py
```

O sistema criará novamente o banco com base no `schema.sql` e inserirá os dados-base.

Essa etapa é útil quando houver alterações no modelo do banco ou quando for preparar uma demonstração limpa.

---

## Funcionalidades principais

### Aluno

* cadastrar aluno;
* fazer login;
* excluir a própria conta;
* listar alunos em rota administrativa simples.

### Turmas

* visualizar turmas disponíveis;
* matricular-se em uma turma;
* remover matrícula;
* visualizar as turmas do aluno;
* atualizar status quando já houver histórico;
* enviar ementa em PDF;
* baixar ementa cadastrada;
* apagar ementa cadastrada.

### Conteúdos

* cadastrar conteúdo relacionado a uma turma;
* editar conteúdo;
* excluir conteúdo.

A exclusão respeita a integridade referencial. Se houver estudos vinculados ao conteúdo, o sistema não permite excluir o conteúdo antes de excluir os estudos relacionados.

### Estudos

* cadastrar estudo vinculado a um conteúdo;
* editar estudo;
* excluir estudo.

### Avaliações

* consultar avaliações das disciplinas relacionadas às turmas em que o aluno está matriculado.

### Feedback

* cadastrar feedback para uma turma em que o aluno está matriculado;
* editar feedback;
* excluir feedback.

Ao cadastrar um feedback, a trigger do banco cria automaticamente o registro correspondente no histórico do aluno.

### Histórico

* consultar o histórico acadêmico;
* visualizar semestre, disciplina, professor, status, faltas e menção;
* atualizar faltas e menção.

O histórico é exibido por meio da view `vw_historico_aluno`.

---

## Principais tabelas do banco

* `Aluno` — armazena os alunos cadastrados.
* `Professor` — armazena professores.
* `Disciplina` — armazena disciplinas.
* `Curso` — armazena cursos.
* `Curso_Disc` — relaciona cursos e disciplinas.
* `Turma` — representa uma oferta de disciplina com professor, horário, sala e ementa.
* `Aluno_Turma` — relaciona alunos e turmas, representando a matrícula.
* `Conteudo` — armazena conteúdos cadastrados pelo aluno.
* `Estudos` — armazena sessões de estudo vinculadas a conteúdos.
* `Avaliacao` — armazena avaliações de cada turma.
* `Feedback` — armazena feedbacks do aluno sobre turmas/professores.
* `Historico` — armazena o histórico acadêmico gerado após o feedback.

---

## View

O projeto possui a view:

```sql
vw_historico_aluno
```

Ela junta dados de:

* `Historico`;
* `Aluno`;
* `Turma`;
* `Disciplina`;
* `Professor`.

Essa view facilita a exibição do histórico na aplicação, evitando que a rota precise montar manualmente todos os joins.

---

## Procedures

O projeto possui procedures no PostgreSQL para operações que envolvem mais de uma tabela.

Exemplos:

```sql
sp_matricular_aluno_turma
```

Usada para matricular um aluno em uma turma.

```sql
sp_excluir_aluno_cascata
```

Usada para excluir um aluno e os registros associados a ele na ordem correta, respeitando as chaves estrangeiras.

---

## Trigger

O projeto possui a trigger:

```sql
trg_feedback_cria_historico
```

Ela é executada automaticamente após a inserção de um feedback na tabela `Feedback`.

A função da trigger é criar um registro na tabela `Historico` para o aluno e a turma avaliados, caso esse registro ainda não exista.

Fluxo:

```text
Aluno cadastra Feedback
        ↓
Banco executa a trigger
        ↓
Registro é criado em Historico
        ↓
Histórico passa a aparecer na tela do aluno
```

---

## Armazenamento de arquivo binário

A tabela `Turma` possui os campos:

```sql
ementa_nome VARCHAR(100),
ementa_pdf BYTEA
```

Esses campos permitem armazenar a ementa da disciplina diretamente no banco de dados.

O sistema permite:

* fazer upload da ementa;
* baixar a ementa cadastrada;
* apagar a ementa.

---

## Integridade referencial entre Conteúdo e Estudos

A tabela `Estudos` possui uma chave estrangeira para `Conteudo`:

```sql
FOREIGN KEY (cod_cont) REFERENCES Conteudo(cod_cont) ON DELETE RESTRICT
```

Isso significa que um conteúdo não pode ser excluído se ainda existirem estudos vinculados a ele.

Na aplicação, ao tentar excluir um conteúdo que possui estudos, o sistema mostra uma mensagem informando que é necessário excluir primeiro os estudos relacionados.

---

## Modelos do projeto

O projeto possui:

* Modelo de Entidade Relacionamento;
* Modelo Relacional;
* script SQL de criação do banco;
* camada de persistência separada;
* interface gráfica para o usuário;
* CRUD funcionando;
* view;
* procedure;
* trigger;
* inserção de dado binário.


---

## Indicação do uso de IA

Ferramentas de IA foram utilizadas como apoio para:

* revisão da organização do projeto;
* auxílio na migração do banco SQLite para PostgreSQL;
* revisão do script SQL;
* apoio na documentação;

