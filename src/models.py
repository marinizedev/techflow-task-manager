"""Modelos de domínio do TechFlow Task Manager."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class StatusTarefa(Enum):
    """Status possíveis de uma tarefa (colunas do Kanban)."""

    A_FAZER = "A Fazer"
    EM_PROGRESSO = "Em Progresso"
    CONCLUIDO = "Concluído"


@dataclass
class Tarefa:
    """Representa uma tarefa da equipe."""

    titulo: str
    descricao: str = ""
    status: StatusTarefa = StatusTarefa.A_FAZER
    criada_em: datetime = field(default_factory=datetime.now)
    id: Optional[int] = None

    def validar(self) -> None:
        """Garante que a tarefa tenha um título preenchido."""
        if not self.titulo or not self.titulo.strip():
            raise ValueError("O título é obrigatório.")

    def alterar_status(self, novo: StatusTarefa) -> None:
        """Altera o status, aceitando apenas valores de StatusTarefa."""
        if not isinstance(novo, StatusTarefa):
            raise ValueError("Status inválido.")
        self.status = novo