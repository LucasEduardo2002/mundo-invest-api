from pydantic import BaseModel, EmailStr, Field
from datetime import datetime


"""Schemas Pydantic usados pela API.

Este módulo define os modelos de entrada para as rotas principais do
aplicativo. Os `Field` já contêm validações básicas e descrições que
facilitam documentação automática (OpenAPI).
"""


class CriarCliente(BaseModel):
    """Payload esperado ao criar um novo cliente.

    Campos:
    - `cliente_nome` (str): nome do cliente, mínimo 2 caracteres.
    - `cliente_email` (EmailStr): e-mail válido.
    - `tipo_solicitacao` (str): motivo/descrição da solicitação.
    - `valor_patrimonio` (float): valor do patrimônio (> 0).
    """
    cliente_nome: str = Field(..., min_length=2, description="Nome do cliente")
    # O EmailStr do Pydantic já valida se o formato do email é correto
    cliente_email: EmailStr
    tipo_solicitacao: str = Field(..., min_length=1, description="Motivo do contato")
    valor_patrimonio: float = Field(..., gt=0, description="Patrimônio investido")


class WebhookPipefy(BaseModel):
    """Modelo do payload recebido do Pipefy ao atualizar um card.

    Campos:
    - `event_id` (str): identificador único do evento (usado para idempotência).
    - `card_id` (str): identificador do card no Pipefy.
    - `cliente_email` (EmailStr): e-mail do cliente associado ao card.
    - `timestamp` (datetime): horário do evento (ISO 8601).
    """
    event_id: str = Field(..., description="ID único do evento")
    card_id: str = Field(..., description="ID do card movimentado")
    cliente_email: EmailStr
    timestamp: datetime