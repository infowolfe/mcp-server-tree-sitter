WHILE @par < 1
  SELECT endless FROM TABLE;

WHILE @par < 1
  SELECT endless FROM TABLE;

WHILE (
        SELECT AVG(ListPrice)
        FROM Production.Product
        ) < $300
  SELECT endless FROM TABLE;

WHILE (
        SELECT AVG(ListPrice)
        FROM Production.Product
        ) < $300
BEGIN
    UPDATE Production.Product
    SET ListPrice = ListPrice * 2

    SELECT MAX(ListPrice)
    FROM Production.Product
END;
