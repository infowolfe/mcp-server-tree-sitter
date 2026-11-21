CREATE INDEX ON tab(col);

CREATE UNIQUE INDEX CONCURRENTLY
IF NOT EXISTS idx1
ON tab USING HASH(col ASC)
WHERE tab.col > 10;

CREATE UNIQUE INDEX foo_index ON foo (
	md5(COALESCE(cat, '')) COLLATE some_collation ASC NULLS LAST,
	dog some_operator_class(1),
	(cow / 2)
);

CREATE INDEX idx_sharding_clustering
  ON tree.sitter (shard_1 HASH, foo, bar);

CREATE INDEX idx_sharding_clustering
  ON tree.sitter ((shard_1, shard_2) HASH, foo, bar);

CREATE INDEX idx_covering ON tree.sitter (other_id, foo) INCLUDE (bar, baz);

CREATE INDEX code_idx ON films (code) TABLESPACE indexspace SPLIT INTO 2 TABLETS;
