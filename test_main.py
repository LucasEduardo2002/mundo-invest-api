from fastapi.testclient import TestClient
from app.main import app
import uuid

client = TestClient(app)

def test_criar_cliente_payload_valido():
    email_unico = f"cliente_{uuid.uuid4()}@exemplo.com"
    payload = {
        "cliente_nome": "Teste Cliente",
        "cliente_email": email_unico,
        "tipo_solicitacao": "investimento",
        "valor_patrimonio": 150000.0
    }
    
    # CORREÇÃO: Removida a barra no final
    response = client.post("/clientes", json=payload)
    
    assert response.status_code == 201
    assert response.json()["status_inicial"] == "Aguardando Análise"
    assert "cliente_id" in response.json()

def test_webhook_e_idempotencia():
    email_unico = f"webhook{uuid.uuid4()}@exemplo.com"
    
    # CORREÇÃO: Removida a barra no final
    client.post("/clientes", json={
        "cliente_nome": "Lucas",
        "cliente_email": email_unico,
        "tipo_solicitacao": "Abertura de conta",
        "valor_patrimonio": 150000.0
    })
    
    event_id_unico = str(uuid.uuid4())
    webhook_payload = {
        "event_id": event_id_unico,
        "card_id": "card_123456",
        "cliente_email": email_unico,
        "timestamp": "2026-05-27T12:00:00Z"
    }
    
    # CORREÇÃO: webhooks no plural
    response_1 = client.post("/webhooks/pipefy/card-updated", json=webhook_payload)
    
    assert response_1.status_code == 200
    assert response_1.json()["prioridade_definida"] == "prioridade_normal"

    response_2 = client.post("/webhooks/pipefy/card-updated", json=webhook_payload)
    
    assert response_2.status_code == 200
    assert "Evento já processado anteriormente" in response_2.json()["mensagem"]