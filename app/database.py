import sqlite3

DB_NAME = "mundo_invest.db"
"""Nome do arquivo de banco de dados SQLite usado localmente.

Este projeto usa um banco leve para facilitar testes e desenvolvimento.
Em produção, substitua por uma solução gerenciada e adequada a
concorrência.
"""


def get_db_connection():
    """Retorna uma conexão SQLite configurada para o aplicativo.

    - `check_same_thread=False` permite acesso a partir de múltiplas threads
      na execução síncrona de testes e durante o ciclo de vida do FastAPI
      quando usado com o TestClient.
    - `row_factory=sqlite3.Row` facilita acesso por nome das colunas.
    """
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Inicializa o esquema do banco de dados se ainda não existir.

    Cria duas tabelas principais:
    - `clientes`: armazenagem básica de clientes e dados relevantes.
    - `webhooks_processados`: registro de event_id para garantir idempotência.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_nome TEXT NOT NULL,
            cliente_email TEXT NOT NULL UNIQUE,
            tipo_solicitacao TEXT NOT NULL,
            valor_patrimonio REAL NOT NULL,
            status TEXT DEFAULT 'Aguardando Análise',
            prioridade TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS webhooks_processados (
            event_id TEXT PRIMARY KEY,
            processado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()