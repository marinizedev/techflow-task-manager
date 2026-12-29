"""Persistência das tarefas em SQLite."""

import sqlite3
from contextlib import closing
from datetime import datetime

from models import Prioridade, StatusTarefa, Tarefa


class TarefaRepository:
    """Cuida exclusivamente do acesso ao banco de dados."""

    def __init__(self, caminho_banco: str = "tarefas.db") -> None:
        self.caminho_banco = caminho_banco
        self._criar_tabela()

    def _executar(self, sql: str, parametros: tuple = ()):
        """Executa um comando, confirma a transação e fecha a conexão."""
        with closing(sqlite3.connect(self.caminho_banco)) as conexao, conexao:
            cursor = conexao.execute(sql, parametros)
            return cursor.fetchall(), cursor.lastrowid

    def _criar_tabela(self) -> None:
        self._executar(
            """
            CREATE TABLE IF NOT EXISTS tarefas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                descricao TEXT NOT NULL,
                status TEXT NOT NULL,
                criada_em TEXT NOT NULL
            )
            """
        )

        self._migrar()

    def _migrar(self) -> None:
        """Adiciona a prioridade a bancos criados antes da mudança."""
        colunas, _ = self._executar("PRAGMA table_info(tarefas)")
        if "prioridade" not in [coluna[1] for coluna in colunas]:
            self._executar(
                "ALTER TABLE tarefas "
                "ADD COLUMN prioridade TEXT NOT NULL DEFAULT 'MEDIA'"
            )

    @staticmethod
    def _montar(linha: tuple) -> Tarefa:
        """Converte uma linha do banco em um objeto Tarefa."""
        id_, titulo, descricao, status, criada_em, prioridade = linha
        return Tarefa(
            id=id_,
            titulo=titulo,
            descricao=descricao,
            status=StatusTarefa[status],
            criada_em=datetime.fromisoformat(criada_em),
            prioridade=Prioridade[prioridade],
        )

    def criar(self, tarefa: Tarefa) -> int:
        tarefa.validar()
        _, novo_id = self._executar(
            "INSERT INTO tarefas (titulo, descricao, status, criada_em, prioridade) "
            "VALUES (?, ?, ?, ?, ?)",
            (tarefa.titulo.strip(), tarefa.descricao,
             tarefa.status.name, tarefa.criada_em.isoformat(),
             tarefa.prioridade.name),
        )
        tarefa.id = novo_id
        return novo_id

    def listar(self) -> list:
        linhas, _ = self._executar(
            "SELECT id, titulo, descricao, status, criada_em, prioridade "
            "FROM tarefas ORDER BY id"
        )
        tarefas = [self._montar(linha) for linha in linhas]
        # As mais urgentes primeiro; empate mantém a ordem de cadastro
        return sorted(tarefas, key=lambda t: -t.prioridade.value)

    def buscar_por_id(self, id: int):
        """Retorna a tarefa ou None, caso não exista."""
        linhas, _ = self._executar(
            "SELECT id, titulo, descricao, status, criada_em, prioridade "
            "FROM tarefas WHERE id = ?",
            (id,),
        )
        return self._montar(linhas[0]) if linhas else None

    def atualizar(self, tarefa: Tarefa) -> None:
        tarefa.validar()
        self._executar(
            "UPDATE tarefas SET titulo = ?, descricao = ?, status = ?, "
            "prioridade = ? WHERE id = ?",
            (tarefa.titulo.strip(), tarefa.descricao,
             tarefa.status.name,
             tarefa.prioridade.name, tarefa.id),
        )

    def excluir(self, id: int) -> None:
        self._executar("DELETE FROM tarefas WHERE id = ?", (id,))

    def contar_por_status(self) -> dict:
        contagem = {status: 0 for status in StatusTarefa}
        linhas, _ = self._executar(
            "SELECT status, COUNT(*) FROM tarefas GROUP BY status"
        )
        for status, total in linhas:
            contagem[StatusTarefa[status]] = total
        return contagem