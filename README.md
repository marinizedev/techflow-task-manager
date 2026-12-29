# TechFlow Task Manager

Sistema web de gerenciamento de tarefas, desenvolvido como projeto da disciplina de Engenharia de Software do curso de Análise e Desenvolvimento de Sistemas (UniFECAF).

> **Status:** em desenvolvimento

## Contexto

A TechFlow Solutions, empresa fictícia de soluções em software, foi contratada por uma startup de logística para desenvolver um sistema baseado em metodologias ágeis, capaz de acompanhar o fluxo de trabalho da equipe.

## Objetivo

Oferecer um sistema simples para registrar tarefas, acompanhar o andamento de cada uma e visualizar o desempenho da equipe.

## Escopo inicial

- Cadastrar, listar, editar e excluir tarefas (CRUD)
- Alterar o status da tarefa: A Fazer, Em Progresso ou Concluído
- Exibir a quantidade de tarefas em cada status
- Validar os dados informados (ex.: título obrigatório)

## Mudança de escopo

**Solicitação:** a startup de logística pediu a priorização de tarefas críticas, como entregas com prazo curto.

**Justificativa:** sem prioridade, tarefas urgentes ficavam misturadas às comuns, com risco de atraso.

**O que mudou:**

- Cada tarefa tem prioridade Baixa, Média (padrão), Alta ou Crítica
- As mais urgentes aparecem primeiro em cada coluna
- Tarefas já cadastradas receberam prioridade Média, sem perda de dados

A mudança foi registrada como um novo card no Kanban antes da implementação.

## Metodologia

O projeto adota o **Kanban**, adequado a um desenvolvimento individual por permitir um fluxo contínuo e visual, sem papéis ou ciclos fixos.

O quadro é mantido no GitHub Projects, com três colunas:

| Coluna | Significado |
| --- | --- |
| To Do | Tarefas planejadas |
| In Progress | Tarefas em execução |
| Done | Tarefas concluídas |

Os commits seguem o padrão semântico (`feat`, `fix`, `test`, `docs`, `ci`).

## Tecnologias

- Python e Flask
- SQLite
- Pytest (testes automatizados)
- Ruff (qualidade do código)
- GitHub Actions (integração contínua)

## Estrutura do projeto

```text
techflow-task-manager/
├── src/      # código da aplicação
├── tests/    # testes automatizados
├── docs/     # diagramas e documentação
└── README.md
```

## Como executar

```bash
git clone https://github.com/marinizedev/techflow-task-manager.git
cd techflow-task-manager

python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

pip install -r requirements.txt
python src/app.py
```

Depois, acesse `http://127.0.0.1:5000`.

## Testes e qualidade

```bash
pip install -r requirements-dev.txt
ruff check src tests
pytest -v
```

O GitHub Actions executa essas verificações a cada push na branch `main`.

## Autora

**Marinize Santana** · [GitHub](https://github.com/marinizedev) · [LinkedIn](https://linkedin.com/in/marinize-santana-47bb2b372)
