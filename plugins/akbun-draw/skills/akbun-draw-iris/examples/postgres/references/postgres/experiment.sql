-- Run once with psql in a new, disposable PostgreSQL 17 cluster.
\set ON_ERROR_STOP on
CREATE EXTENSION pageinspect;
CREATE EXTENSION pg_walinspect;
CREATE EXTENSION pg_buffercache;
CREATE TABLE users(id integer PRIMARY KEY, name text NOT NULL);
INSERT INTO users
SELECT i, CASE WHEN i=2042 THEN '지우' ELSE 'guest-' || i::text END
FROM generate_series(1,4096) AS g(i);
CREATE TABLE drinks(id integer PRIMARY KEY, name text NOT NULL);
INSERT INTO drinks VALUES (1,'커피'),(2,'라테'),(3,'모카'),(4,'홍차');
CREATE TABLE orders(id integer PRIMARY KEY, drink_id integer NOT NULL, qty integer NOT NULL);
INSERT INTO orders VALUES (1,2,1),(2,1,3),(3,2,2),(4,3,1),(5,4,4),(6,9,2);
ANALYZE users;
ANALYZE drinks;
ANALYZE orders;
SELECT json_build_object('version',current_setting('server_version'),'block',current_setting('block_size'),'sync',current_setting('synchronous_commit'),'fsync',current_setting('fsync'));
SELECT json_agg(t ORDER BY id) FROM orders t;
SELECT json_agg(t ORDER BY id) FROM drinks t;
SELECT json_build_object('root',root,'level',level) FROM bt_metap('users_pkey');
SELECT json_agg(itemoffset ORDER BY itemoffset) FROM bt_page_items('users_pkey',7) WHERE htid='(11,7)'::tid;
SELECT json_agg(t) FROM (SELECT itemoffset,ctid::text AS child, data FROM bt_page_items('users_pkey',3)) t;
SELECT json_agg(t) FROM (SELECT itemoffset,htid::text AS pos,data FROM bt_page_items('users_pkey',7) WHERE itemoffset BETWEEN 211 AND 215) t;
SELECT json_agg(t) FROM (SELECT ctid::text AS pos,id,name FROM users WHERE id BETWEEN 2040 AND 2044) t;
SELECT json_agg(t) FROM (SELECT ctid::text AS pos,id,name AS label FROM drinks ORDER BY id) t;
SELECT json_agg(t) FROM (SELECT ctid::text AS pos,id,drink_id,qty FROM orders ORDER BY id) t;
BEGIN;
SET LOCAL enable_indexscan=off;
SET LOCAL enable_bitmapscan=off;
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF) SELECT name FROM users WHERE id = 2042;
ROLLBACK;
CHECKPOINT;
SELECT json_agg(pg_buffercache_evict(bufferid)) FROM pg_buffercache WHERE relfilenode=pg_relation_filenode('users'::regclass) AND relforknumber=0 AND reldatabase=(SELECT oid FROM pg_database WHERE datname=current_database()) AND relblocknumber=11;
EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING OFF) SELECT name FROM users WHERE id = 2042;
SELECT json_agg(t) FROM (SELECT name FROM users WHERE id = 2042) t;
EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING OFF) SELECT name FROM users WHERE id = 2042;
SELECT json_agg(t) FROM (SELECT name FROM users WHERE id = 2042) t;
EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING OFF) SELECT id, qty FROM orders;
SELECT json_agg(t) FROM (SELECT id, qty FROM orders) t;
EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING OFF) SELECT id, qty FROM orders WHERE qty >= 3;
SELECT json_agg(t) FROM (SELECT id, qty FROM orders WHERE qty >= 3) t;
EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING OFF) SELECT o.id, d.name FROM orders o JOIN drinks d ON o.drink_id = d.id;
SELECT json_agg(t) FROM (SELECT o.id, d.name FROM orders o JOIN drinks d ON o.drink_id = d.id) t;
EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING OFF) SELECT name FROM drinks WHERE id = 2;
SELECT json_agg(t) FROM (SELECT name FROM drinks WHERE id = 2) t;
EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING OFF) SELECT sum(qty) FROM orders WHERE drink_id = 2;
SELECT json_agg(t) FROM (SELECT sum(qty) FROM orders WHERE drink_id = 2) t;
EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING OFF) SELECT name FROM drinks WHERE id = (SELECT drink_id FROM orders WHERE id = 4);
SELECT json_agg(t) FROM (SELECT name FROM drinks WHERE id = (SELECT drink_id FROM orders WHERE id = 4)) t;
EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING OFF) SELECT id FROM orders WHERE qty >= 3 UNION ALL SELECT id FROM orders WHERE drink_id = 2;
SELECT json_agg(t) FROM (SELECT id FROM orders WHERE qty >= 3 UNION ALL SELECT id FROM orders WHERE drink_id = 2) t;
SELECT pg_current_wal_insert_lsn() AS before_insert \gset
BEGIN;
SELECT pg_current_xact_id() AS tx \gset
EXPLAIN (ANALYZE, BUFFERS, WAL, FORMAT JSON, TIMING OFF) INSERT INTO orders (id, drink_id, qty) VALUES (7, 2, 3);
COMMIT;
SELECT json_agg(json_build_object('type',resource_manager,'action',record_type,'length',record_length,'description',description) ORDER BY start_lsn) FROM pg_get_wal_records_info(:'before_insert',pg_current_wal_flush_lsn()) WHERE xid::text=:'tx';
SELECT json_agg(t) FROM (SELECT ctid::text AS pos,id,drink_id,qty FROM orders ORDER BY id) t;
SELECT json_agg(t) FROM (SELECT itemoffset,htid::text AS pos FROM bt_page_items('orders_pkey',1) WHERE htid='(0,7)'::tid) t;
