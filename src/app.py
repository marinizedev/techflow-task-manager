"""Aplicação web do TechFlow Task Manager."""

from flask import Flask, abort, redirect, render_template, request, url_for

from models import Tarefa
from repository import TarefaRepository


def criar_app(caminho_banco: str = "tarefas.db") -> Flask:
    """Cria a aplicação. O banco é configurável para facilitar os testes."""
    app = Flask(__name__)
    repositorio = TarefaRepository(caminho_banco)

    @app.get("/")
    def listar():
        return render_template("index.html", tarefas=repositorio.listar())

    @app.post("/tarefas")
    def cadastrar():
        tarefa = Tarefa(
            titulo=request.form.get("titulo", ""),
            descricao=request.form.get("descricao", "").strip(),
        )
        try:
            repositorio.criar(tarefa)
        except ValueError as erro:
            # Reexibe a página com a mensagem de validação
            return render_template(
                "index.html",
                tarefas=repositorio.listar(),
                erro=str(erro),
            ), 400
        return redirect(url_for("listar"))

    @app.route("/tarefas/<int:id>/editar", methods=["GET", "POST"])
    def editar(id):
        tarefa = repositorio.buscar_por_id(id)
        if tarefa is None:
            abort(404)
        if request.method == "GET":
            return render_template("editar.html", tarefa=tarefa)

        tarefa.titulo = request.form.get("titulo", "")
        tarefa.descricao = request.form.get("descricao", "").strip()
        try:
            repositorio.atualizar(tarefa)
        except ValueError as erro:
            return render_template(
                "editar.html", tarefa=tarefa, erro=str(erro)
            ), 400
        return redirect(url_for("listar"))

    @app.post("/tarefas/<int:id>/excluir")
    def excluir(id):
        if repositorio.buscar_por_id(id) is None:
            abort(404)
        repositorio.excluir(id)
        return redirect(url_for("listar"))

    return app


if __name__ == "__main__":
    criar_app().run(debug=True)