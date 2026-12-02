# Repository instructions

## Project

- This is a Java/Maven training project using Java 8, Spark 2.0.0 (Scala 2.11),
  and MySQL Connector/J 5.1.6. Maintain compatibility unless an upgrade is
  explicitly requested.
- Examples are under `src/main/java/com/v2maestros/spark/bda`: `train` contains
  demonstrations, `practice` contains exercises, `apply` contains solutions,
  and `common` contains shared helpers. Input data is under `data`.
- Follow the existing example's structure and APIs when changing it. Preserve
  instructional behavior and update the README when workflows change.

## Build and validation

- Build with Java 8 and `mvn package`. There are currently no Java test files
  under `src/test`; run the smallest relevant build or job for the change.
- Run `docker compose config --quiet` when changing Compose configuration.
  For shell changes, check Bash syntax and keep `.sh` files LF-terminated as
  specified by `.gitattributes`.
- Some examples deliberately remain running in `ExerciseUtils.hold()` to keep
  the Spark UI available. Stop only the specific test processes or containers
  you start. Spark output directories cannot already exist; do not delete
  existing output or database volumes without checking first.

## Spark and Docker

- `SparkConnection` defaults to `local[2]` and accepts the `spark.master` and
  `spark.sql.warehouse.dir` JVM properties. Preserve both local IntelliJ and
  Docker standalone-cluster workflows when modifying shared configuration.
- Compose's `spark` service runs locally; `cluster-job` and `spark-submit`
  target the optional master and worker. `YourFirstSparkProgram` and
  `SparkStreamingDemo` hardcode local mode. Do not assume every example runs
  on the standalone worker.
- The Compose driver and worker mount `data` at `/app/data`; `out` is not
  mounted. The worker has two cores, so a long-running job can leave subsequent
  applications waiting. `scripts/submit-spark-job.sh --help` describes the
  Bash submission interface.
- `SparkSQLDemo` reads MySQL `demo.demotable`; Compose initializes sample data
  from `docker/mysql/init.sql` only on first creation of the MySQL volume.
  The included database setup is for local training, not production.
