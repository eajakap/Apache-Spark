\getenv db_user POSTGRES_USER
\getenv db_password POSTGRES_PASSWORD
SET password_encryption = 'md5';
ALTER ROLE :"db_user" PASSWORD :'db_password';
