@ECHO OFF
SETLOCAL

SET "PG_DUMP=C:\Program Files\PostgreSQL\18\bin\pg_dump.exe"
SET "HOST=localhost"
SET "PORT=5433"
SET "BAZA=django_masini"
SET "SCHEMA=django"
SET "UTILIZATOR=luca1"
SET "FISIER=backup.sql"

SET "TABELE="app_magazin_categorie" "app_magazin_brand" "app_magazin_model" "app_magazin_sediu" "app_magazin_serviciuaditional" "app_magazin_masina" "app_magazin_masina_servicii" "app_magazin_fotografie""

IF EXIST %FISIER% DEL %FISIER%

IF NOT DEFINED PGPASSWORD SET /P PGPASSWORD=Parola pentru %UTILIZATOR%: 

ECHO Realizam procesarea tabelelor
(FOR %%t IN (%TABELE%) DO (
    ECHO Tabelul %%t
    "%PG_DUMP%" --column-inserts --data-only --inserts -h %HOST% -U %UTILIZATOR% -p %PORT% --schema %SCHEMA% -d %BAZA% -t %%t >> %FISIER%
))

SET PGPASSWORD=
ECHO Backup creat in %FISIER%
ENDLOCAL