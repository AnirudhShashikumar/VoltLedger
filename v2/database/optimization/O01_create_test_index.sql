-- Run after the baseline on the isolated experiment target.
CREATE INDEX ix_payment_posted_at ON payment (posted_at);
