"""Aplicação web do TechFlow Task Manager."""

from flask import Flask, abort, redirect, render_template, request, url_for

from models import Prioridade, StatusTarefa, Tarefa
from repository import TarefaRepository


def criar_app(caminho_banco: str = "tarefas.db") -> Flask:
    """Cria a aplicação. O banco é configurável para facilitar os testes."""
    app = Flask(__name__)
    repositorio = TarefaRepository(caminho_banco)

    def ler_prioridade() -> Prioridade:
        """Converte o campo do formulário, recusando valores inválidos."""
        nome = request.form.get("prioridade", "MEDIA")
        if nome not in Prioridade.__members__:
            abort(400)
        return Prioridade[nome]

    def dados_da_pagina():
        """Reúne o que a página inicial precisa exibir."""
        return {
            "tarefas": repositorio.listar(),
            "contagem": repositorio.contar_por_status(),
            "opcoes": list(StatusTarefa),
            "prioridades": list(Prioridade),
        }

    @app.get("/")
    def listar():
        return render_template("index.html", **dados_da_pagina())

    @app.post("/tarefas")
    def cadastrar():
        tarefa = Tarefa(
            titulo=request.form.get("titulo", ""),
            descricao=request.form.get("descricao", "").strip(),
            prioridade=ler_prioridade(),
        )
        try:
            repositorio.criar(tarefa)
        except ValueError as erro:
            # Reexibe a página com a mensagem de validação
            return render_template(
                "index.html",
                **dados_da_pagina(),
                erro=str(erro),
            ), 400
        return redirect(url_for("listar"))

    @app.route("/tarefas/<int:id>/editar", methods=["GET", "POST"])
    def editar(id):
        tarefa = repositorio.buscar_por_id(id)
        if tarefa is None:
            abort(404)
        if request.method == "GET":
            return render_template(
                "editar.html", tarefa=tarefa, prioridades=list(Prioridade)
            )

        tarefa.titulo = request.form.get("titulo", "")
        tarefa.descricao = request.form.get("descricao", "").strip()
        tarefa.prioridade = ler_prioridade()
        try:
            repositorio.atualizar(tarefa)
        except ValueError as erro:
            return render_template(
                "editar.html",
                tarefa=tarefa,
                prioridades=list(Prioridade),
                erro=str(erro),
            ), 400
        return redirect(url_for("listar"))

    @app.post("/tarefas/<int:id>/excluir")
    def excluir(id):
        if repositorio.buscar_por_id(id) is None:
            abort(404)
        repositorio.excluir(id)
        return redirect(url_for("listar"))

    @app.post("/tarefas/<int:id>/status")
    def mudar_status(id):
        tarefa = repositorio.buscar_por_id(id)
        if tarefa is None:
            abort(404)
        nome = request.form.get("status", "")
        if nome not in StatusTarefa.__members__:
            abort(400)
        tarefa.alterar_status(StatusTarefa[nome])
        repositorio.atualizar(tarefa)
        return redirect(url_for("listar"))

    return app


if __name__ == "__main__":
    criar_app().run(debug=True)