CREATE PROCEDURE insert_data(a integer, b integer)
LANGUAGE SQL
AS $$
BEGIN
INSERT INTO tbl VALUES (a);
INSERT INTO tbl VALUES (b);
END;
$$;

CREATE PROCEDURE insert_data(a integer, b integer)
LANGUAGE SQL
AS $body$
BEGIN
INSERT INTO tbl VALUES (a);
INSERT INTO tbl VALUES (b);
END;
$body$;

CREATE OR REPLACE PROCEDURE public.refresh_cache()
LANGUAGE SQL
AS $$
DELETE FROM cache;
$$;

CREATE PROCEDURE dbo.GetUsers(@status int)
AS
BEGIN
  SELECT * FROM users
END;

CREATE PROCEDURE dbo.UpdateCount(@id int)
AS
BEGIN
  DECLARE @cnt int
  SELECT @cnt FROM tbl
END;

CREATE PROCEDURE dbo.ProcessData(@id int)
AS
BEGIN
  BEGIN
    SELECT * FROM tbl_a
  END
  BEGIN
    SELECT * FROM tbl_b
  END
END;

CREATE PROCEDURE cleanup()
LANGUAGE SQL
AS $$
DELETE FROM temp_data;
$$;

CREATE PROCEDURE admin_reset(uid integer)
LANGUAGE SQL
SECURITY DEFINER
AS $$
DELETE FROM sessions;
$$;

DROP PROCEDURE my_procedure;

DROP PROCEDURE IF EXISTS my_procedure;

DROP PROCEDURE IF EXISTS public.my_procedure CASCADE;
