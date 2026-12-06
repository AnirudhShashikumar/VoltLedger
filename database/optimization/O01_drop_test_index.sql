-- Remove only the experimental index created by O01 after preserving its plans.
DROP INDEX ix_payments_posted_at ON voltledger_test.payments;
