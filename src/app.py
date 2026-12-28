"""Aplicação web do TechFlow Task Manager."""

from flask import Flask, redirect, render_template, request, url_for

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

    return app


if __name__ == "__main__":
    criar_app().run(debug=True)