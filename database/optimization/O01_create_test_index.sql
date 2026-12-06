-- O01 experiment only. Execute after capturing the baseline in voltledger_test.
CREATE INDEX ix_payments_posted_at ON voltledger_test.payments (posted_at);
