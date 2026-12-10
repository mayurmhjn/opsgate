-- Orders report for one customer's recent activity.
-- Runs in about 8 seconds on the local dev database (about 2M orders).
SELECT o.id,
       o.created_at,
       c.email,
       SUM(oi.quantity * oi.unit_price) AS order_total
FROM orders o
JOIN customers c ON c.id = o.customer_id
JOIN order_items oi ON oi.order_id = o.id
WHERE date_trunc('day', o.created_at) >= date_trunc('day', now() - interval '30 days')
  AND lower(c.email) = 'jane.doe@example.com'
GROUP BY o.id, o.created_at, c.email
ORDER BY o.created_at DESC;
