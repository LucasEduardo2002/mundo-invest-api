# Mundo Invest API - Integração Pipefy

API desenvolvida em Python para o teste técnico da EWZ Capital. O sistema gerencia a criação de clientes, mapeia payloads GraphQL para o Pipefy e processa webhooks de atualização com regras de negócio e idempotência.

## Tecnologias Utilizadas
- **Python 3**
- **FastAPI**
- **SQLite**
- **Pytest**

## Como Executar Localmente

1. **Clone ou extraia o repositório** e acesse a pasta do projeto:
   
   bash
   cd mundo-invest-api

2. **Crie e ative o ambiente virtual**:

    # Windows
    python -m venv venv
    .\venv\Scripts\activate

    # Linux/macOS
    python3 -m venv venv
    source venv/bin/activate

3. **Instale as dependências:**

    pip install fastapi uvicorn pydantic[email] pytest httpx

4. **Inicie o servidor:**

    uvicorn app.main:app --reload
    
    ### A API estará rodando em http://127.0.0.1:8000. Você pode acessar a documentação interativa automática (Swagger) em http://127.0.0.1:8000/docs.


## Como Rodar os Testes

1. **Com o ambiente virtual ativado e na raiz do projeto, execute o comando abaixo:**
    
    pytest -v
    
**Os testes cobrem:**

    Criação de cliente com payload válido (Garantindo o status HTTP 201).

    Processamento do webhook com aplicação da regra de negócio de prioridade.

    Verificação de Idempotência.

## Exemplos de Requisição (cURL)

1. Criar Cliente (POST /clientes)

curl -X 'POST' \
  '[http://127.0.0.1:8000/clientes](http://127.0.0.1:8000/clientes)' \
  -H 'Content-Type: application/json' \
  -d '{
  "cliente_nome": "João Silva",
  "cliente_email": "joao.silva@example.com",
  "tipo_solicitacao": "Atualização cadastral",
  "valor_patrimonio": 250000
}'

2. Webhook Pipefy (POST /webhook/pipefy/card-updated)

curl -X 'POST' \
  '[http://127.0.0.1:8000/webhooks/pipefy/card-updated](http://127.0.0.1:8000/webhooks/pipefy/card-updated)' \
  -H 'Content-Type: application/json' \
  -d '{
  "event_id": "evt_12345",
  "card_id": "card_456",
  "cliente_email": "joao.silva@example.com",
  "timestamp": "2026-05-28T12:00:00Z"
}'


## Visão de Produção na AWS (Escalabilidade)


1. Em um cenário real de produção para a Mundo Invest, a arquitetura deixaria de ser em um servidor local e passaria para um modelo Serverless, porque é ideal para lidar com a imprevisibilidade de chamadas de webhooks e otimização de custos em nuvem:

2. AWS API Gateway: Os endpoints do FastAPI seriam envelopados por um API Gateway para receber os webhooks do Pipefy.

3. AWS Lambda: O API Gateway acionaria uma função AWS Lambda em Python responsável por executar a validação do Pydantic, aplicar a regra de prioridade do patrimônio e disparar a Mutation do GraphQL para o Pipefy.

4. Persistência de Dados Híbrida (Amazon DynamoDB + Aurora PostgreSQL): O banco SQLite local seria substituído por uma estratégia de persistência na nuvem, separando a carga de trabalho de validação de eventos da carga de trabalho financeira:
    
    * Amazon DynamoDB : Lidar com milhares de webhooks simultâneos em um banco relacional pode causar enfileiramento e *locks* de tabela. Para a verificação de idempotência, usaríamos o DynamoDB, configurando o `event_id` como *Partition Key*, pois a AWS garante em nível de infraestrutura que processamentos duplicados sejam barrados instantaneamente, antes mesmo de acionar a regra de negócio. Além disso, um recurso de TTL seria ativado para limpar o histórico de eventos antigos automaticamente, mantendo a tabela enxuta e barata.

    * Amazon Aurora PostgreSQL Serverless : Após a requisição passar pela barreira de idempotência do DynamoDB, a atualização real dos dados do cliente exige integridade transacional, algo que um banco relacional é mais adequado. com o Aurora PostgreSQL o cluster relacional escalaria sua capacidade de CPU e memória em frações de segundo para absorver picos operacionais, reduzindo a infraestrutura ociosa fora do horário comercial.
