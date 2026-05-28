from fastapi import FastAPI, status, HTTPException
from app.schemas import CriarCliente, WebhookPipefy
from app.database import init_db, get_db_connection


app = FastAPI()

# Inicializa o esquema do banco de dados se necessário (SQLite local).
init_db()


@app.post("/clientes", status_code=status.HTTP_201_CREATED)
def criar_cliente(cliente: CriarCliente):
    """Cria um registro de cliente e simula a criação de um card externo.

    Esta função valida o payload via Pydantic (`CriarCliente`), persiste os
    dados no banco local e retorna uma resposta resumida para o cliente HTTP.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            '''
            INSERT INTO clientes (cliente_nome, cliente_email, tipo_solicitacao, valor_patrimonio)
            VALUES (?, ?, ?, ?)
        ''', (cliente.cliente_nome, cliente.cliente_email, cliente.tipo_solicitacao, cliente.valor_patrimonio)
        )

        cliente_id = cursor.lastrowid
        conn.commit()

        # Monta (apenas para debug) a mutation GraphQL que seria enviada ao Pipefy
        mutation_create_card = f'''
        mutation {{
            createCard(
                input: {{
                    pipe_id: 12345678,
                    title: "Novo Cliente: {cliente.cliente_nome}",
                    fields_attributes: [
                        {{field_id: "nome_do_cliente", field_value: "{cliente.cliente_nome}"}},
                        {{field_id: "email", field_value: "{cliente.cliente_email}"}},
                        {{field_id: "patrimonio", field_value: "{cliente.valor_patrimonio}"}}
                    ]
                }}
            ) {{
                card {{ title }}
            }}
        }}
        '''

        print("\nSimulando chamada para API do Pipefy com a seguinte mutation:")
        print(mutation_create_card)

        return {
            "mensagem": "Cliente recebido com sucesso.",
            "cliente_id": cliente_id,
            "dados_validados": cliente.model_dump(),
            "status_inicial": "Aguardando Análise"
        }
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Erro no servidor: {str(e)}")
    finally:
        conn.close()


@app.post("/webhooks/pipefy/card-updated", status_code=status.HTTP_200_OK)
def webhook_pipefy(payload: WebhookPipefy):
    """Processa um webhook de atualização de card do Pipefy.

    Implementa idempotência por `event_id`, atualiza prioridade no banco e
    retorna o resultado da operação.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute('SELECT event_id FROM webhooks_processados WHERE event_id = ?', (payload.event_id,))
        if cursor.fetchone():
            return {"mensagem": "Evento já processado anteriormente."}

        cursor.execute("SELECT id, valor_patrimonio FROM clientes WHERE cliente_email = ?", (payload.cliente_email,))
        cliente = cursor.fetchone()

        if not cliente:
            raise HTTPException(status_code=404, detail="Cliente não encontrado.")

        valor_patrimonio = cliente["valor_patrimonio"]

        if valor_patrimonio > 200000:
            prioridade = "prioridade_alta"
        else:
            prioridade = "prioridade_normal"

        mutation_update_card = f'''
        mutation {{
            atualizarPrioridade: updateCardField(
                input: {{card_id: "{payload.card_id}", field_id: "prioridade", new_value: "{prioridade}"}}
            ) {{ success }}

            atualizarStatus: updateCardField(
                input: {{card_id: "{payload.card_id}", field_id: "status", new_value: "Processado"}}
            ) {{ success }}
        }}
        '''

        print("\nSimulando update no Pipefy")
        print(mutation_update_card)

        cursor.execute(
            '''
            UPDATE clientes
            SET status = 'Processado', prioridade = ?
            WHERE cliente_email = ?
        ''', (prioridade, payload.cliente_email)
        )

        cursor.execute('INSERT INTO webhooks_processados (event_id) VALUES (?)', (payload.event_id,))

        conn.commit()
        return {"mensagem": "Webhook processado com sucesso.", "cliente_email": payload.cliente_email, "prioridade_definida": prioridade}

    except Exception as e:
        conn.rollback()
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=f"Erro no servidor: {str(e)}")
    finally:
        conn.close()
