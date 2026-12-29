"""Testes automatizados do TechFlow Task Manager."""

import sqlite3
from contextlib import closing

import pytest

from app import criar_app
from models import Prioridade, StatusTarefa, Tarefa
from repository import TarefaRepository


@pytest.fixture
def caminho_banco(tmp_path):
    """Banco temporário: cada teste começa vazio."""
    return str(tmp_path / "teste.db")


@pytest.fixture
def repositorio(caminho_banco):
    return TarefaRepository(caminho_banco)


@pytest.fixture
def cliente(caminho_banco):
    return criar_app(caminho_banco).test_client()


@pytest.mark.parametrize("titulo", ["", "   "])
def test_titulo_vazio_e_rejeitado(titulo):
    with pytest.raises(ValueError):
        Tarefa(titulo=titulo).validar()


def test_criar_e_buscar_tarefa(repositorio):
    novo_id = repositorio.criar(Tarefa(titulo="Definir rota"))
    tarefa = repositorio.buscar_por_id(novo_id)
    assert tarefa.titulo == "Definir rota"
    assert tarefa.status == StatusTarefa.A_FAZER


def test_contar_por_status(repositorio):
    repositorio.criar(Tarefa(titulo="A"))
    repositorio.criar(Tarefa(titulo="B", status=StatusTarefa.CONCLUIDO))
    contagem = repositorio.contar_por_status()
    assert contagem[StatusTarefa.A_FAZER] == 1
    assert contagem[StatusTarefa.EM_PROGRESSO] == 0
    assert contagem[StatusTarefa.CONCLUIDO] == 1


def test_cadastro_pela_tela(cliente):
    resposta = cliente.post(
        "/tarefas", data={"titulo": "Conferir carga"}, follow_redirects=True
    )
    assert resposta.status_code == 200
    assert "Conferir carga" in resposta.get_data(as_text=True)


def test_cadastro_sem_titulo_retorna_erro(cliente):
    resposta = cliente.post("/tarefas", data={"titulo": "  "})
    assert resposta.status_code == 400


def test_editar_tarefa(cliente, repositorio):
    novo_id = repositorio.criar(Tarefa(titulo="Antigo"))
    cliente.post(f"/tarefas/{novo_id}/editar", data={"titulo": "Novo"})
    assert repositorio.buscar_por_id(novo_id).titulo == "Novo"


def test_alterar_status(cliente, repositorio):
    novo_id = repositorio.criar(Tarefa(titulo="A"))
    cliente.post(f"/tarefas/{novo_id}/status", data={"status": "CONCLUIDO"})
    assert repositorio.buscar_por_id(novo_id).status == StatusTarefa.CONCLUIDO


def test_status_invalido(cliente, repositorio):
    novo_id = repositorio.criar(Tarefa(titulo="A"))
    resposta = cliente.post(f"/tarefas/{novo_id}/status", data={"status": "X"})
    assert resposta.status_code == 400


def test_excluir_tarefa(cliente, repositorio):
    novo_id = repositorio.criar(Tarefa(titulo="A"))
    cliente.post(f"/tarefas/{novo_id}/excluir")
    assert repositorio.buscar_por_id(novo_id) is None


def test_tarefas_criticas_aparecem_primeiro(repositorio):
    repositorio.criar(Tarefa(titulo="Comum", prioridade=Prioridade.BAIXA))
    repositorio.criar(Tarefa(titulo="Urgente", prioridade=Prioridade.CRITICA))
    assert [t.titulo for t in repositorio.listar()] == ["Urgente", "Comum"]


def test_cadastro_com_prioridade(cliente, repositorio):
    cliente.post("/tarefas", data={"titulo": "A", "prioridade": "ALTA"})
    assert repositorio.listar()[0].prioridade == Prioridade.ALTA


def test_prioridade_invalida(cliente):
    resposta = cliente.post("/tarefas", data={"titulo": "A", "prioridade": "X"})
    assert resposta.status_code == 400


def test_banco_antigo_recebe_prioridade(caminho_banco):
    with closing(sqlite3.connect(caminho_banco)) as conexao, conexao:
        conexao.execute(
            "CREATE TABLE tarefas (id INTEGER PRIMARY KEY, titulo TEXT, "
            "descricao TEXT, status TEXT, criada_em TEXT)"
        )
        conexao.execute(
            "INSERT INTO tarefas VALUES "
            "(1, 'Antiga', '', 'A_FAZER', '2026-12-28T10:00:00')"
        )
    tarefa = TarefaRepository(caminho_banco).buscar_por_id(1)
    assert tarefa.prioridade == Prioridade.MEDIA