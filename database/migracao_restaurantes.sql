-- Para bancos criados antes da conta de restaurante. Os dados existentes são preservados.
ALTER TABLE restaurantes
    ADD COLUMN email VARCHAR(150) UNIQUE,
    ADD COLUMN senha_hash VARCHAR(255);

-- Restaurantes antigos permanecem disponíveis para consulta, mas não têm login.
-- A tabela usuarios antiga é preservada e não é mais utilizada pela aplicação.
