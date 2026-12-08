-- Append only double entry ledger (PostgreSQL). Controls REC-01, REC-02, TXN-01.
CREATE TABLE ledger_entries (
    entry_id      text PRIMARY KEY,
    currency      char(3) NOT NULL,
    reverses      text REFERENCES ledger_entries(entry_id),
    created_at    timestamptz NOT NULL DEFAULT now(),
    created_by    text NOT NULL
);

CREATE TABLE ledger_lines (
    entry_id      text NOT NULL REFERENCES ledger_entries(entry_id),
    line_no       smallint NOT NULL,
    account       text NOT NULL,
    debit_minor   bigint NOT NULL DEFAULT 0 CHECK (debit_minor >= 0),
    credit_minor  bigint NOT NULL DEFAULT 0 CHECK (credit_minor >= 0),
    PRIMARY KEY (entry_id, line_no),
    CHECK ((debit_minor = 0) <> (credit_minor = 0))
);

-- Balance check at commit time. Lines for an entry are inserted in one transaction.
CREATE FUNCTION assert_entry_balanced() RETURNS trigger AS $$
BEGIN
    IF (SELECT sum(debit_minor) - sum(credit_minor) FROM ledger_lines WHERE entry_id = NEW.entry_id) <> 0 THEN
        RAISE EXCEPTION 'ledger entry % not balanced', NEW.entry_id;
    END IF;
    RETURN NULL;
END $$ LANGUAGE plpgsql;

CREATE CONSTRAINT TRIGGER ledger_balanced
    AFTER INSERT ON ledger_lines
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION assert_entry_balanced();

-- Idempotency records (TXN-03, TXN-04).
CREATE TABLE idempotency_keys (
    client_id     text NOT NULL,
    idem_key      text NOT NULL,
    request_hash  char(64) NOT NULL,
    status        text NOT NULL CHECK (status IN ('in_flight', 'done')),
    response      jsonb,
    created_at    timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (client_id, idem_key)
);

-- Processed webhook events (HOOK-03).
CREATE TABLE webhook_events (
    provider      text NOT NULL,
    event_id      text NOT NULL,
    received_at   timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (provider, event_id)
);

-- Application role: append only on the ledger.
REVOKE ALL ON ledger_entries, ledger_lines FROM payments_app;
GRANT SELECT, INSERT ON ledger_entries, ledger_lines TO payments_app;
GRANT SELECT, INSERT, UPDATE ON idempotency_keys TO payments_app;
GRANT SELECT, INSERT ON webhook_events TO payments_app;
