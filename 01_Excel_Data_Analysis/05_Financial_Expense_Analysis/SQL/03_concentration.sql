-- 03_concentration.sql
-- Who and where the money goes: top deputies, parties, states and suppliers.
SELECT deputy, COUNT(*) AS records, ROUND(SUM(amount), 2) AS amount
FROM expenses GROUP BY deputy ORDER BY amount DESC LIMIT 10;

SELECT party, COUNT(*) AS records, ROUND(SUM(amount), 2) AS amount
FROM expenses GROUP BY party ORDER BY amount DESC LIMIT 10;

SELECT state, COUNT(*) AS records, ROUND(SUM(amount), 2) AS amount
FROM expenses GROUP BY state ORDER BY amount DESC LIMIT 10;

SELECT supplier, COUNT(*) AS records, ROUND(SUM(amount), 2) AS amount
FROM expenses GROUP BY supplier ORDER BY amount DESC LIMIT 10;
