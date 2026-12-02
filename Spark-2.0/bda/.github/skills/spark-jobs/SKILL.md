---
name: spark-jobs
description: Run and troubleshoot this project's Spark jobs in IntelliJ or Docker Compose, including standalone cluster scheduling and MySQL connectivity.
---

# Run and troubleshoot Spark jobs

Use the project root as the working directory. Check the relevant main class,
`README.md`, and `docker-compose.yml` before choosing a workflow; do not assume
all examples have the same inputs or execution mode.

## Choose a workflow

- **IntelliJ:** Run a Java main class with Java 8. `SparkConnection` defaults
  to `local[2]`. On Windows, configure `hadoop.home.dir` to a Hadoop home
  containing `bin\winutils.exe`.
- **Docker local mode:** `docker compose up --build` runs the default
  credit-card example. A different class can be run with
  `docker compose run --rm --service-ports spark <fully-qualified-class>`.
  Local-mode jobs do not register with the standalone master.
- **Docker standalone cluster:** In Bash, run
  `bash scripts/submit-spark-job.sh --class <fully-qualified-class> --ui`.
  The script builds the images, starts the master and worker, and submits the
  job in the foreground. Omit `--ui` if port 4040 is unavailable; append `--`
  followed by any application arguments. See `--help` for details.

The standalone workflow works for jobs using `SparkConnection`. The
`YourFirstSparkProgram` and `SparkStreamingDemo` classes hardcode `local[2]`
and do not use the standalone worker.

## Inspect and troubleshoot

1. Check `docker compose --profile cluster ps --all` and inspect the relevant
   container's logs with `docker logs --tail 100 <container>`.
2. Check the master UI at http://localhost:18888/, worker UI at
   http://localhost:18889/, and, when published, application UI at
   http://localhost:4040/jobs/. Configured port overrides can change these.
3. If an application is WAITING, check worker state and free cores in the
   master UI. The default worker has two cores, and an earlier application may
   hold both because examples often call `ExerciseUtils.hold()`. Identify the
   occupying container before stopping it; do not stop another user's job
   without authorization.
4. For one-off jobs, `docker compose stop spark` does not stop containers
   started with `docker compose run`. Use the specific container name with
   `docker stop` when authorized. The submission script names its container
   `spark-submit-job`; manual cluster examples may use `spark-cluster-job`.
5. For `SparkSQLDemo`, start MySQL with
   `docker compose --profile mysql up -d --wait mysql`. Docker jobs use the
   `mysql` service hostname; IntelliJ connects through `localhost:3307` using
   the JVM options in the README. Check `docker/mysql/init.sql` and query the
   actual `demo.demotable` before diagnosing its displayed rows. Initialization
   only runs on a new MySQL volume.
6. Inputs under `data` are mounted into Docker drivers and workers. `out` is
   not mounted, and Spark will not overwrite an existing output path. Inspect
   any existing output before changing or removing it.

Preserve existing containers, output, and database volumes unless the user
authorizes their removal. Report the observed failure and evidence rather
than assuming a cause. Clean up only resources created for the investigation.
