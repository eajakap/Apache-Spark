This is the source code for the course "The Ultimate Apache Spark with Java Course - Hands On"

## Run with Docker

Docker Compose supports both the existing **local mode** and a standalone Spark
master and worker. Docker Desktop (or Docker Engine with Compose) is required.
The images use Java 8 and the Spark version from the selected project: 2.3.1
for projects 1–6, and 2.3.0 for projects 7–9.

The POM specifies PostgreSQL JDBC driver **42.1.4**, not a PostgreSQL server
version. Compose uses PostgreSQL 16 and configures MD5 password authentication
for compatibility with that older driver. This is intended for local development
only; use a supported, newer driver and stronger authentication for production.

### Start PostgreSQL

From the repository root in PowerShell, start only the database:

```powershell
$env:POSTGRES_PASSWORD = "choose-a-local-password"
docker compose up -d postgres
docker compose ps postgres
```

Wait until `docker compose ps postgres` reports the service as healthy.
Connect from IntelliJ or another host application using
`jdbc:postgresql://localhost:5432/course_data`, user `postgres`, and the
password you set above. To open a SQL prompt inside the container:

```powershell
docker compose exec postgres psql -U postgres -d course_data
```

Set `POSTGRES_PORT` before starting Compose to change the host port; set
`POSTGRES_USER` and `POSTGRES_DB` before first initialization to change the
default user and database. Adjust the JDBC URL and `psql` arguments accordingly.
The database, user, and password are initialized only when the
`postgres-data` volume is first created. Changing environment variables later
does not update an existing database; update it explicitly or deliberately
recreate the volume, which deletes its data.

Stop just PostgreSQL with `docker compose stop postgres`; its data remains in
the volume. Use `docker compose up -d postgres` to start it again with the same
settings.

### Run a Spark job in local mode

From the repository root in PowerShell, set a local database password and run
project1:

```powershell
$env:POSTGRES_PASSWORD = "choose-a-local-password"
docker compose build spark
docker compose run --rm spark
```

The job reads `project1/src/main/resources/name_and_comments.txt` and overwrites
the `project1` table in the `course_data` database. Compose starts PostgreSQL
automatically if it is not already running.

To select another project and entry point, set both variables and rebuild:

```powershell
$env:PROJECT = "project8"
$env:JOB_CLASS = "com.jobreadyprogrammer.spark.MapAndReduceRddApp"
docker compose build spark
docker compose run --rm spark
```

`PROJECT` accepts `project1` through `project9`; `JOB_CLASS` must name a class
with a `main` method. Pass application arguments after `spark` if needed. The
image contains the selected project's source resources and Maven runtime
dependencies, and uses that project as its working directory. Rebuild after
changing source files. Some examples refer to external files, Kafka, a socket
server, or HDFS that are not supplied by Compose; configure those paths and
services separately. In a container, `localhost` refers to that container,
not the host.

Stop the database with `docker compose down` (without `-v` to retain data).

## Submit jobs to the Docker Spark cluster

The Python launcher requires Python 3 and discovers the Java entry points in
projects 1–9. It builds the selected project, starts PostgreSQL and the Spark
master and worker, then submits the job in client mode:

```powershell
$env:POSTGRES_PASSWORD = "choose-a-local-password"
python docker\submit.py --list
python docker\submit.py project1
python docker\submit.py project8 com.jobreadyprogrammer.spark.MapAndReduceRddApp
```

Specify the class and add `--` followed by application arguments to pass them
to the job. The launcher defaults to `com.jobreadyprogrammer.spark.Application`
if no class is given.
Set the same `POSTGRES_PASSWORD` used when the database volume was initialized.
Only one selected project and one submitted job should run at a time: the
worker image, application files, Spark version, and job UI port are shared.

The launcher uses `spark-submit --master spark://spark-master:7077`. Each example
still defaults to local mode in IntelliJ, but honors the `spark.master` system
property set by `spark-submit`. The selected project's resources and runtime
dependencies are available at the same `/app` path on the driver and worker.
External paths and services used by some examples still need to be configured
separately.

While the cluster is running, open the master UI at
http://localhost:8080 and the worker UI at http://localhost:8081. The
application UI is at http://localhost:4040 **only while the job is running**;
short examples may finish before it can be opened. UI ports can be changed with
`SPARK_MASTER_UI_PORT`, `SPARK_WORKER_UI_PORT`, and `SPARK_JOB_UI_PORT`.
Spark-generated links may use container hostnames; use the localhost URLs above.
These unauthenticated UIs are bound to localhost for local development only.

For manual submission, first build and start the same services:

```powershell
$env:PROJECT = "project1"
$env:JOB_CLASS = "com.jobreadyprogrammer.spark.Application"
docker compose build spark
docker compose up -d postgres spark-master spark-worker
docker compose run --rm --service-ports spark-submit
```

The `spark-submit` service wraps the actual Spark command and accepts job
arguments after the service name. Advanced users can invoke the binary directly
with `docker compose run --rm --service-ports --entrypoint /opt/spark/bin/spark-submit spark-submit ...`;
when doing so, supply the master, class, application JAR and required driver and
executor configuration explicitly. Use client deploy mode for the provided
examples; cluster deploy mode is not configured.

Stop the cluster with `docker compose down` (without `-v` to retain database
data). The cluster and PostgreSQL are intended for local development, not
production.

## Run project1 in IntelliJ

Use Java 8 and set the application run configuration's working directory to
`$PROJECT_DIR$/project1`. The application defaults to
`jdbc:postgresql://localhost/course_data`, user `postgres`, and password
`password`, preserving the original local setup. Set `JDBC_URL`,
`POSTGRES_USER`, and `POSTGRES_PASSWORD` in the run configuration to use
different connection details, including the password and port of the Compose
database.
