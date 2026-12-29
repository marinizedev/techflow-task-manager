"""Modelos de domínio do TechFlow Task Manager."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class StatusTarefa(Enum):
    """Status possíveis de uma tarefa (colunas do Kanban)."""

    A_FAZER = "A Fazer"
    EM_PROGRESSO = "Em Progresso"
    CONCLUIDO = "Concluído"


class Prioridade(Enum):
    """Prioridade da tarefa, da menor para a maior."""

    BAIXA = 1
    MEDIA = 2
    ALTA = 3
    CRITICA = 4

    @property
    def rotulo(self) -> str:
        return {"BAIXA": "Baixa", "MEDIA": "Média",
                "ALTA": "Alta", "CRITICA": "Crítica"}[self.name]


@dataclass
class Tarefa:
    """Representa uma tarefa da equipe."""

    titulo: str
    descricao: str = ""
    status: StatusTarefa = StatusTarefa.A_FAZER
    criada_em: datetime = field(default_factory=datetime.now)
    id: int | None = None
    prioridade: Prioridade = Prioridade.MEDIA

    def validar(self) -> None:
        """Garante que a tarefa tenha um título preenchido."""
        if not self.titulo or not self.titulo.strip():
            raise ValueError("O título é obrigatório.")

    def alterar_status(self, novo: StatusTarefa) -> None:
        """Altera o status, aceitando apenas valores de StatusTarefa."""
        if not isinstance(novo, StatusTarefa):
            raise TypeError("Status inválido.")
        self.status = novo