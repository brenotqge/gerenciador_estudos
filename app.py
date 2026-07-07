#ROTAS DO FLASK

from datetime import date
from database.connection import inicializar_banco
from io import BytesIO
from flask import Flask, render_template, request, redirect, session, send_file
from database.aluno import (
    listar_alunos,
    inserir_aluno,
    validar_login,
    buscar_aluno,
    excluir_aluno_cascata
)
from database.estudos import (
    listar_conteudos_por_aluno,
    listar_estudos_por_aluno,
    inserir_estudo,
    buscar_estudo,
    atualizar_estudo,
    excluir_estudo
)

from database.conteudo import (
    listar_turmas_do_aluno,
    listar_conteudos_por_aluno as listar_conteudos_cadastrados,
    inserir_conteudo,
    atualizar_conteudo,
    excluir_conteudo
)

from database.feedback import (
    listar_turmas_matriculadas,
    listar_feedbacks_por_aluno,
    inserir_feedback,
    atualizar_feedback,
    excluir_feedback
)

from database.avaliacao import (
    listar_disciplinas_usadas_pelo_aluno,
    listar_avaliacoes_por_disciplina
)

from database.historico import listar_historico_por_aluno, atualizar_historico

from database.turma import (
    listar_turmas_disponiveis,
    listar_turmas_do_aluno,
    matricular_aluno_turma,
    remover_turma_aluno,
    atualizar_status_turma,
    salvar_ementa_turma,
    buscar_ementa_turma,
    apagar_ementa_turma
)


app = Flask(__name__)
app.secret_key = "chave_secreta_do_projeto"

inicializar_banco()


def gerar_semestres_disponiveis():
    """
    Gera as opções válidas de semestre: <ano>.1, <ano>.2 e
    <ano> Férias, para o ano anterior, o atual e o próximo.
    Resolve o item 3 (não deixar digitar '2026.3' ou qualquer
    coisa fora do padrão).
    """
    ano_atual = date.today().year
    semestres = []
    for ano in (ano_atual - 1, ano_atual, ano_atual + 1):
        semestres.append(f"{ano}.1")
        semestres.append(f"{ano}.2")
        semestres.append(f"{ano} Férias")
    return semestres


@app.route("/")
def index():
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def login():
    matricula = request.form["matricula"]
    senha = request.form["senha"]

    aluno = validar_login(matricula, senha)

    if aluno:
        session["matricula"] = aluno["matricula"]
        return redirect("/home")
    else:
        return render_template("login.html", erro="Matrícula ou senha inválida.")


@app.route("/alunos")
def alunos():
    lista_alunos = listar_alunos()
    return render_template("alunos.html", alunos=lista_alunos)


@app.route("/alunos/novo", methods=["POST"])
def novo_aluno():
    matricula = request.form["matricula"]
    nome = request.form["nome"]
    senha = request.form["senha"]

    inserir_aluno(matricula, nome, senha)

    return redirect("/alunos")


@app.route("/alunos/excluir/<int:matricula>")
def excluir_aluno_admin(matricula):
    excluir_aluno_cascata(matricula)
    return redirect("/alunos")


@app.route("/home")
def home():
    if "matricula" not in session:
        return redirect("/")

    aluno = buscar_aluno(session["matricula"])
    return render_template("home.html", aluno=aluno)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ---------- Cadastro (item 1: faltava a rota GET) ----------

@app.route("/cadastro", methods=["GET"])
def tela_cadastro():
    return render_template("cadastro.html")


@app.route("/cadastro", methods=["POST"])
def cadastro():
    matricula = request.form["matricula"]
    nome = request.form["nome"]
    senha = request.form["senha"]

    if buscar_aluno(matricula):
        return render_template(
            "cadastro.html",
            erro="Essa matrícula já está cadastrada. Faça login ou use outra matrícula."
        )

    inserir_aluno(matricula, nome, senha)

    return redirect("/")


# ---------- Exclusão da própria conta (item 2) ----------

@app.route("/conta/excluir", methods=["POST"])
def excluir_conta():
    if "matricula" not in session:
        return redirect("/")

    excluir_aluno_cascata(session["matricula"])
    session.clear()

    return redirect("/")


@app.route("/estudos")
def estudos():
    if "matricula" not in session:
        return redirect("/")

    lista_estudos = listar_estudos_por_aluno(session["matricula"])
    conteudos = listar_conteudos_por_aluno(session["matricula"])

    return render_template(
        "estudos.html",
        estudos=lista_estudos,
        conteudos=conteudos
    )


@app.route("/estudos/novo", methods=["POST"])
def novo_estudo():
    if "matricula" not in session:
        return redirect("/")

    cod_cont = request.form["cod_cont"]
    status = request.form["status"]
    data = request.form["data"]
    tempo = request.form["tempo"]

    inserir_estudo(
        cod_cont,
        session["matricula"],
        status,
        data,
        tempo
    )

    return redirect("/estudos")


@app.route("/estudos/editar/<int:cod_est>", methods=["POST"])
def editar_estudo(cod_est):
    if "matricula" not in session:
        return redirect("/")

    # item 7: se o aluno deixar um campo em branco (ex: mexeu só no
    # tempo), mantém o valor que já estava salvo em vez de apagar.
    estudo_atual = buscar_estudo(cod_est)

    cod_cont = request.form.get("cod_cont") or estudo_atual["cod_cont"]
    status = request.form.get("status") or estudo_atual["status"]
    data = request.form.get("data") or estudo_atual["data"]
    tempo = request.form.get("tempo") or estudo_atual["tempo"]

    atualizar_estudo(cod_est, cod_cont, status, data, tempo)

    return redirect("/estudos")


@app.route("/estudos/excluir/<int:cod_est>")
def deletar_estudo(cod_est):
    if "matricula" not in session:
        return redirect("/")

    excluir_estudo(cod_est)

    return redirect("/estudos")


@app.route("/conteudos")
def conteudos():
    if "matricula" not in session:
        return redirect("/")

    turmas = listar_turmas_do_aluno(session["matricula"])
    conteudos = listar_conteudos_cadastrados(session["matricula"])

    return render_template(
        "conteudos.html",
        turmas=turmas,
        conteudos=conteudos
    )


@app.route("/conteudos/novo", methods=["POST"])
def novo_conteudo():
    if "matricula" not in session:
        return redirect("/")

    cod_turma = request.form["cod_turma"]
    titulo = request.form["titulo"]
    descricao = request.form["descricao"]

    inserir_conteudo(
        cod_turma,
        session["matricula"],
        titulo,
        descricao
    )

    return redirect("/conteudos")


@app.route("/conteudos/editar/<int:cod_cont>", methods=["POST"])
def editar_conteudo(cod_cont):
    if "matricula" not in session:
        return redirect("/")

    cod_turma = request.form["cod_turma"]
    titulo = request.form["titulo"]
    descricao = request.form["descricao"]

    atualizar_conteudo(
        cod_cont,
        cod_turma,
        titulo,
        descricao
    )

    return redirect("/conteudos")


@app.route("/conteudos/excluir/<int:cod_cont>")
def deletar_conteudo(cod_cont):
    if "matricula" not in session:
        return redirect("/")

    try:
        excluir_conteudo(cod_cont)
        return redirect("/conteudos")

    except ValueError as erro:
        turmas = listar_turmas_do_aluno(session["matricula"])
        conteudos = listar_conteudos_cadastrados(session["matricula"])

        return render_template(
            "conteudos.html",
            turmas=turmas,
            conteudos=conteudos,
            erro=str(erro)
        )


@app.route("/feedback")
def feedback():
    if "matricula" not in session:
        return redirect("/")

    feedbacks = listar_feedbacks_por_aluno(session["matricula"])
    # item 9: só as turmas em que o aluno está matriculado
    turmas = listar_turmas_matriculadas(session["matricula"])

    return render_template(
        "feedback.html",
        feedbacks=feedbacks,
        turmas=turmas
    )


@app.route("/feedback/novo", methods=["POST"])
def novo_feedback():
    if "matricula" not in session:
        return redirect("/")

    cod_turma = request.form["cod_turma"]
    dificuldade = request.form["dificuldade"]
    comentario = request.form["comentario"]
    nota_prof = request.form["nota_prof"]

    inserir_feedback(
        cod_turma,
        session["matricula"],
        dificuldade,
        comentario,
        nota_prof
    )

    return redirect("/feedback")


@app.route("/feedback/editar/<int:cod_feed>", methods=["POST"])
def editar_feedback(cod_feed):
    if "matricula" not in session:
        return redirect("/")

    cod_turma = request.form["cod_turma"]
    dificuldade = request.form["dificuldade"]
    comentario = request.form["comentario"]
    nota_prof = request.form["nota_prof"]

    atualizar_feedback(
        cod_feed,
        cod_turma,
        dificuldade,
        comentario,
        nota_prof
    )

    return redirect("/feedback")


@app.route("/feedback/excluir/<int:cod_feed>")
def deletar_feedback(cod_feed):
    if "matricula" not in session:
        return redirect("/")

    excluir_feedback(cod_feed)

    return redirect("/feedback")


@app.route("/avaliacoes", methods=["GET", "POST"])
def avaliacoes():
    if "matricula" not in session:
        return redirect("/")

    # item 8: só disciplinas das turmas em que o aluno está matriculado
    disciplinas = listar_disciplinas_usadas_pelo_aluno(session["matricula"])
    avaliacoes = []
    disciplina_selecionada = None

    if request.method == "POST":
        disciplina_selecionada = request.form["cod_disc"]
        avaliacoes = listar_avaliacoes_por_disciplina(disciplina_selecionada)

    return render_template(
        "avaliacoes.html",
        disciplinas=disciplinas,
        avaliacoes=avaliacoes,
        disciplina_selecionada=disciplina_selecionada
    )


@app.route("/historico")
def historico():
    if "matricula" not in session:
        return redirect("/")

    dados_historico = listar_historico_por_aluno(session["matricula"])

    return render_template(
        "historico.html",
        historico=dados_historico
    )


@app.route("/historico/atualizar/<int:cod_turma>", methods=["POST"])
def atualizar_dados_historico(cod_turma):
    if "matricula" not in session:
        return redirect("/")

    faltas = request.form["faltas"]
    mencao = request.form.get("mencao", "")

    atualizar_historico(
        session["matricula"],
        cod_turma,
        faltas,
        mencao
    )

    return redirect("/historico")


@app.route("/historico/excluir/<int:cod_turma>")
def excluir_historico(cod_turma):
    # item 10: não deixa excluir do histórico diretamente. O Historico
    # agora é criado automaticamente pela trigger quando o aluno
    # cadastra um Feedback (ver schema.sql) e representa um registro
    # acadêmico permanente — por isso ele não é removido nem quando o
    # aluno cancela a matrícula em "Minhas Turmas" (Aluno_Turma).
    if "matricula" not in session:
        return redirect("/")

    dados_historico = listar_historico_por_aluno(session["matricula"])

    return render_template(
        "historico.html",
        historico=dados_historico,
        erro=(
            "Não é possível excluir registros do histórico. Ele é um registro "
            "acadêmico permanente, criado automaticamente ao cadastrar um "
            "feedback para a turma, e continua existindo mesmo que você remova "
            "sua matrícula em Minhas Turmas."
        )
    )


@app.route("/turmas")
def turmas():
    if "matricula" not in session:
        return redirect("/")

    minhas_turmas = listar_turmas_do_aluno(session["matricula"])
    turmas_disponiveis = listar_turmas_disponiveis(session["matricula"])
    semestres = gerar_semestres_disponiveis()
    semestre_padrao = f"{date.today().year}.1"

    return render_template(
        "turma.html",
        minhas_turmas=minhas_turmas,
        turmas_disponiveis=turmas_disponiveis,
        semestres=semestres,
        semestre_padrao=semestre_padrao
    )


@app.route("/turmas/matricular", methods=["POST"])
def matricular_turma():
    if "matricula" not in session:
        return redirect("/")

    cod_turma = request.form["cod_turma"]
    semestre = request.form["semestre"]

    matricular_aluno_turma(
        session["matricula"],
        cod_turma,
        semestre
    )

    return redirect("/turmas")


@app.route("/turmas/remover/<int:cod_turma>")
def remover_turma(cod_turma):
    if "matricula" not in session:
        return redirect("/")

    remover_turma_aluno(session["matricula"], cod_turma)

    return redirect("/turmas")


@app.route("/turmas/status/<int:cod_turma>", methods=["POST"])
def atualizar_status(cod_turma):
    # item 5: rota que faltava (o formulário já existia no template)
    if "matricula" not in session:
        return redirect("/")

    status = request.form["status"]

    atualizar_status_turma(session["matricula"], cod_turma, status)

    return redirect("/turmas")


@app.route("/turmas/ementa/<int:cod_turma>", methods=["POST"])
def upload_ementa(cod_turma):
    if "matricula" not in session:
        return redirect("/")

    arquivo = request.files["ementa"]

    if arquivo.filename == "":
        return redirect("/turmas")

    arquivo_bytes = arquivo.read()

    salvar_ementa_turma(
        cod_turma,
        arquivo.filename,
        arquivo_bytes
    )

    return redirect("/turmas")


@app.route("/turmas/ementa/<int:cod_turma>")
def baixar_ementa(cod_turma):
    if "matricula" not in session:
        return redirect("/")

    ementa = buscar_ementa_turma(cod_turma)

    if not ementa or not ementa["ementa_pdf"]:
        return "Nenhuma ementa cadastrada para esta turma."

    return send_file(
        BytesIO(ementa["ementa_pdf"]),
        download_name=ementa["ementa_nome"],
        as_attachment=True
    )


@app.route("/turmas/ementa/excluir/<int:cod_turma>", methods=["POST"])
def excluir_ementa(cod_turma):
    if "matricula" not in session:
        return redirect("/")

    apagar_ementa_turma(cod_turma)

    return redirect("/turmas")


if __name__ == "__main__":
    app.run(debug=True)
