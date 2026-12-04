.bail on
PRAGMA page_size=4096;
PRAGMA journal_mode=WAL;
PRAGMA synchronous=NORMAL;
PRAGMA cache_size=-8192;

CREATE TABLE customer(id INTEGER PRIMARY KEY, region INTEGER NOT NULL, name TEXT NOT NULL);
CREATE TABLE orders(id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL, status INTEGER NOT NULL,
                    cents INTEGER NOT NULL, ordered_at INTEGER NOT NULL, note TEXT NOT NULL);
CREATE TABLE events(id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL, kind INTEGER NOT NULL);
BEGIN;
WITH RECURSIVE ids(n) AS (VALUES(1) UNION ALL SELECT n+1 FROM ids WHERE n < 12000)
INSERT INTO customer SELECT n, n%32, printf('customer-%06d', n) FROM ids;
WITH RECURSIVE ids(n) AS (VALUES(1) UNION ALL SELECT n+1 FROM ids WHERE n < :n_orders)
INSERT INTO orders
SELECT n, (n*19)%12000+1, n%7, (n*37)%18000+50, 1700000000+n*11,
       printf('purchase batch %d warehouse region %d',n%101,n%32) FROM ids;
INSERT INTO events SELECT id, id, id%5 FROM orders WHERE id%3=0;
COMMIT;
CREATE INDEX orders_by_customer ON orders(customer_id, ordered_at);
CREATE INDEX orders_by_status ON orders(status, ordered_at);
CREATE INDEX events_by_order ON events(order_id);
ANALYZE;
PRAGMA wal_checkpoint(TRUNCATE);

SELECT c.region,count(*),sum(o.cents)
  FROM customer c JOIN orders o ON o.customer_id=c.id
  WHERE o.status IN (1,2,3) GROUP BY c.region ORDER BY c.region;
SELECT status, count(*), avg(cents) FROM orders WHERE ordered_at BETWEEN 1700100000 AND 1701000000
  GROUP BY status ORDER BY status;
SELECT customer_id, sum(cents) AS total FROM orders GROUP BY customer_id ORDER BY total DESC,customer_id LIMIT 50;
SELECT order_id,kind,dense_rank() OVER (PARTITION BY kind ORDER BY order_id DESC)
  FROM events WHERE order_id BETWEEN 10000 AND 50000 ORDER BY order_id LIMIT 50;
SELECT json_extract(json_object('order',id,'total',cents),'$.total')
  FROM orders WHERE id BETWEEN 37 AND 47 ORDER BY id;
CREATE VIRTUAL TABLE notes USING fts5(note, content='orders', content_rowid='id');
INSERT INTO notes(notes) VALUES('rebuild');
SELECT count(*) FROM notes WHERE notes MATCH '"warehouse region" AND batch';
BEGIN;
UPDATE orders SET status=6, cents=cents+5 WHERE customer_id BETWEEN 50 AND 650;
DELETE FROM events WHERE order_id BETWEEN 22000 AND 24500;
COMMIT;
SELECT count(*),sum(cents),sum(status) FROM orders;
SELECT kind,count(*) FROM events GROUP BY kind ORDER BY kind;
PRAGMA integrity_check;
