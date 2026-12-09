-- Move old orders out of the hot table.
INSERT INTO orders_archive
SELECT * FROM orders
WHERE status = 'cancelled' AND created_at < now() - interval '90 days';

DELETE FROM orders
WHERE created_at < now() - interval '90 days';

INSERT INTO schema_migrations (version) VALUES ('0042');
