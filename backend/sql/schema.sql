-- Run once: psql -U postgres -d insurance_bot -f sql/schema.sql

CREATE TABLE IF NOT EXISTS insurance_policies (
    id               SERIAL PRIMARY KEY,
    policy_number    VARCHAR(20)     UNIQUE NOT NULL,
    policy_type      VARCHAR(50)     NOT NULL,
    holder_name      VARCHAR(100)    NOT NULL,
    holder_email     VARCHAR(100),
    holder_phone     VARCHAR(15),
    premium_amount   DECIMAL(10,2),
    coverage_amount  DECIMAL(12,2),
    deductible       DECIMAL(10,2),
    start_date       DATE,
    end_date         DATE,
    status           VARCHAR(20)     DEFAULT 'active',
    created_at       TIMESTAMP       DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS insurance_claims (
    id               SERIAL PRIMARY KEY,
    claim_number     VARCHAR(20)     UNIQUE NOT NULL,
    policy_id        INTEGER         REFERENCES insurance_policies(id),
    policy_number    VARCHAR(20),
    claim_type       VARCHAR(50),
    description      TEXT,
    claim_amount     DECIMAL(10,2),
    approved_amount  DECIMAL(10,2),
    status           VARCHAR(20)     DEFAULT 'pending',
    filed_date       DATE,
    settled_date     DATE,
    adjuster_notes   TEXT,
    created_at       TIMESTAMP       DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS policy_documents (
    id               SERIAL PRIMARY KEY,
    policy_type      VARCHAR(50),
    document_title   VARCHAR(200),
    content          TEXT,
    category         VARCHAR(100),
    created_at       TIMESTAMP       DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS conversation_history (
    id                   SERIAL PRIMARY KEY,
    session_id           VARCHAR(100)    NOT NULL,
    user_message         TEXT,
    bot_response         TEXT,
    retrieved_context    TEXT,
    confidence_score     DECIMAL(4,3),
    flagged_hallucination BOOLEAN        DEFAULT FALSE,
    created_at           TIMESTAMP       DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS agent_logs (
    id           SERIAL PRIMARY KEY,
    session_id   VARCHAR(100),
    tool_used    VARCHAR(100),
    tool_input   JSONB,
    tool_output  TEXT,
    latency_ms   INTEGER,
    created_at   TIMESTAMP   DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for common query patterns
CREATE INDEX IF NOT EXISTS idx_policies_holder   ON insurance_policies(LOWER(holder_name));
CREATE INDEX IF NOT EXISTS idx_policies_type     ON insurance_policies(policy_type, status);
CREATE INDEX IF NOT EXISTS idx_claims_policy     ON insurance_claims(policy_number);
CREATE INDEX IF NOT EXISTS idx_claims_status     ON insurance_claims(status);
CREATE INDEX IF NOT EXISTS idx_conv_session      ON conversation_history(session_id, created_at);
CREATE INDEX IF NOT EXISTS idx_logs_session      ON agent_logs(session_id, created_at);