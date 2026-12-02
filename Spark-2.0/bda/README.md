# Spark Big Data Analytics

Java examples and exercises covering Spark RDDs, SQL, streaming, machine learning, and credit-card default analysis. This project uses Spark 2.0.0, Java 8, and Maven. Jobs use `local[2]` by default; an optional Docker Compose standalone master and worker are also available.

## Initialize the Docker environment

1.  Install and start Docker Desktop (or Docker Engine with the Compose plugin).
    
2.  Open a terminal in the project root and build the application image:
    
    ```powershell
    docker compose build
    ```
    
3.  Optionally start the MySQL demo database:
    
    ```powershell
    docker compose --profile mysql up -d --wait mysql
    ```
    
    The database initialization script runs only when the MySQL data volume is first created.
    
4.  Start the standalone Spark master and worker:
    
    ```powershell
    docker compose --profile cluster up -d --build spark-master spark-worker
    ```
    
5.  Open the master UI at [http://localhost:18888](http://localhost:18888). From Git Bash or WSL with Docker integration enabled, submit the default example:
    
    ```bash
    bash scripts/submit-spark-job.sh
    ```
    

See the sections below for IntelliJ setup, other job options, and stopping containers.

## Run in IntelliJ IDEA

1.  Install a Java 8 JDK and IntelliJ IDEA. Install Maven if you also want to build from a terminal.
2.  Select **File > Open**, choose this project's root directory, and open it as a Maven project. Allow IntelliJ to import the dependencies from `pom.xml`.
3.  In **File > Project Structure**, set the project SDK to your Java 8 JDK. In **Settings > Build, Execution, Deployment > Build Tools > Maven > Runner**, select the same JDK if using IntelliJ's Maven runner.
4.  On Windows, put a Hadoop-compatible `winutils.exe` in `C:hadoopbinwinutils.exe` (or use your own Hadoop home directory).
5.  Open **Run > Edit Configurations**, add an **Application** configuration, and select a main class, for example `com.v2maestros.spark.bda.apply.CreditCardDefaultersSolution`. Set the working directory to the project root and, on Windows, set **VM options** to `-Dhadoop.home.dir=C:hadoop`. Adjust the path if necessary.
6.  Run the configuration. The Spark UI is normally at [http://localhost:4040](http://localhost:4040). Many examples intentionally remain running after showing their output; use IntelliJ's Stop button to end them.

For `SparkSQLDemo`, first start MySQL as described below, then append these VM options to its IntelliJ run configuration:

```text
-Ddemo.jdbc.url=jdbc:mysql://localhost:3307/demo -Ddemo.jdbc.user=spark_demo -Ddemo.jdbc.password=spark_demo
```

The JDBC defaults remain `jdbc:mysql://localhost:3306/demo`, user `root`, and an empty password when no options are supplied, for compatibility with the original local example.

## Run with Docker Compose

1.  Install Docker Desktop or Docker Engine with the Compose plugin and start Docker.
    
2.  Open a terminal in the project root and build the image:
    
    ```powershell
    docker compose build
    ```
    
3.  Run the default credit-card analysis:
    
    ```powershell
    docker compose up
    ```
    
4.  View the output in the terminal and, while the job runs, open [http://localhost:4040](http://localhost:4040). Stop the job with Ctrl+C.
    
5.  To run another main class instead, stop the default job and run:
    
    ```powershell
    docker compose run --rm --service-ports spark com.v2maestros.spark.bda.train.YourFirstSparkProgram
    ```
    
    Replace the class name with another main class. Omit `--service-ports` if you do not need the Spark UI or port 4040 is already in use. Rebuild the image after changing Java source files.
    

The default image uses Java 8 and runs the existing Spark libraries in local mode. Windows `winutils.exe` is not needed inside the Linux container. The host `data` directory is mounted read-write at `/app/data`, so input files are available and output persists on the host. The container's SQL warehouse uses `/tmp/spark-warehouse`.

### Spark web interfaces

Interface

URL

Availability

Master

[http://localhost:18888/](http://localhost:18888/)

While the standalone master is running

Worker

[http://localhost:18889/](http://localhost:18889/)

While the standalone worker is running

Application jobs

[http://localhost:4040/jobs/](http://localhost:4040/jobs/)

While a Spark application is running with port 4040 published

Jobs run by the `spark` service use local mode and do not appear on the standalone master UI. Use `cluster-job` to run a job on the master and worker.

## Run on a standalone Spark master

The optional cluster runs Spark 2.0.0 with one master and one worker. Start it from the project root:

```powershell
docker compose --profile cluster up -d --build spark-master spark-worker
docker compose --profile cluster ps
```

Open the master UI at [http://localhost:18888](http://localhost:18888) and confirm that one worker is listed. Click the worker link to open its UI, or go directly to [http://localhost:18889](http://localhost:18889). The master URL for containers on the Compose network is `spark://spark-master:7077`. The master is also published at `127.0.0.1:7077`. If these ports are in use, set `SPARK_MASTER_UI_PORT`, `SPARK_MASTER_PORT`, or `SPARK_WORKER_UI_PORT` before starting Compose; use the corresponding port in the browser. The UI links are configured for a browser on the Docker host.

After changing the worker settings on an existing cluster, recreate it with `docker compose --profile cluster up -d spark-worker`. This interrupts any job running on that worker.

### Run SparkOperationsDemo on the cluster

The `spark` service runs jobs locally inside one container, so those jobs appear at [http://localhost:4040](http://localhost:4040) but **not** in the standalone master's application list. To run `SparkOperationsDemo` on the master and worker:

1.  Start the master and worker using the commands above. If you have a one-off local job named `spark-job` using port 4040, stop it first:
    
    ```powershell
    docker stop spark-job
    ```
    
2.  Build the job image and submit the example from the project root:
    
    ```powershell
    docker compose --profile cluster build cluster-job
    docker compose --profile cluster run --rm --name spark-cluster-job --use-aliases --service-ports cluster-job com.v2maestros.spark.bda.train.SparkOperationsDemo
    ```
    
3.  Check **Running Applications** at [http://localhost:18888](http://localhost:18888). The application UI is at [http://localhost:4040](http://localhost:4040). This example stays running after completing its operations; stop it with Ctrl+C or `docker stop spark-cluster-job` in another terminal.
    

The example writes `out/auto-data-modified.csv`. The cluster driver and worker do not mount `out`, so this output is container-local and is not preserved on the host. Spark refuses to overwrite an existing output path. For example, a previous run on the same worker may leave that path behind; inspect it before removing it or choose a different output path in the example.

### Run other cluster jobs

To run a job on the worker, use the `cluster-job` service with `--use-aliases` so the worker can reach the driver:

```powershell
docker compose --profile cluster build cluster-job
docker compose --profile cluster run --rm --name spark-cluster-job --use-aliases --service-ports cluster-job com.v2maestros.spark.bda.practice.SparkSQLPractice
```

Replace the final class name with a job that uses `SparkConnection`, such as `com.v2maestros.spark.bda.apply.CreditCardDefaultersSolution`. Its Spark UI is at [http://localhost:4040](http://localhost:4040) while running. Run one cluster job at a time: its driver uses the shared `cluster-job` network alias, and the worker has two cores. Stop a running job with Ctrl+C or `docker stop spark-cluster-job` in another terminal.

### Submit with spark-submit

From a Bash terminal on the Docker host (for example, Git Bash on Windows), or WSL with Docker integration enabled, run the script from the project root:

```bash
bash scripts/submit-spark-job.sh
```

The script starts the master and worker, builds an image containing the project JAR and Spark 2.0.0, and runs `spark-submit` in a temporary driver container. The default class is `SparkSQLPractice`. To choose another class and publish the application UI at [http://localhost:4040/jobs/](http://localhost:4040/jobs/):

```bash
bash scripts/submit-spark-job.sh --class com.v2maestros.spark.bda.apply.CreditCardDefaultersSolution --ui
```

Stop any container already using port 4040 before using `--ui`. Omit that option to run without publishing the application UI. To pass arguments to a main class, append `-- first second`, for example:

```bash
bash scripts/submit-spark-job.sh --class com.example.MyJob -- first second
```

For usage, run `bash scripts/submit-spark-job.sh --help`. The job runs in the foreground; stop it with Ctrl+C or `docker stop spark-submit-job` from another terminal. The temporary driver is removed when it stops, but the master and worker remain running.

Check the master UI at [http://localhost:18888/](http://localhost:18888/) for running and completed applications. Use one cluster job at a time: the worker has two cores, and an existing job may hold them even after printing its results. The script mounts `data` on the driver and worker but does not persist `out`; see the `SparkOperationsDemo` output warning above. For `SparkSQLDemo`, start MySQL first as described below. The two examples that hardcode `local[2]` do not use the standalone worker even when submitted with this script.

#### Troubleshooting a WAITING application

The master UI can show an application as **WAITING** even when the master is ALIVE. Check the worker's free cores and the **Running Applications** list at [http://localhost:18888/](http://localhost:18888/). The default worker has two cores; an earlier job may still hold both, even after displaying its results.

Check running containers and the earlier job's output:

```bash
docker compose --profile cluster ps --all
docker logs --tail 50 spark-cluster-job
```

If that earlier `spark-cluster-job` is no longer needed, stop it to release its resources:

```bash
docker stop spark-cluster-job
```

Refresh the master UI and check whether the waiting application starts. If the earlier job has a different container name, use that name instead; do not stop the waiting `spark-submit-job` unless you intend to cancel it.

The `YourFirstSparkProgram` and `SparkStreamingDemo` examples hardcode `local[2]` and will not use the standalone worker. Other examples that use `SparkConnection` select the master through the `spark.master` JVM property; without it they retain their local-mode behavior. The driver and worker both mount the same host `data` directory at `/app/data`, which is needed for local file paths. For `SparkSQLDemo`, start MySQL as described below first.

To stop the cluster without stopping MySQL or deleting data:

```powershell
docker compose --profile cluster stop spark-worker spark-master
```

This is an unauthenticated development cluster, not a production deployment. The master and worker UI ports are bound to loopback; do not expose them to untrusted networks.

### Check and stop Docker jobs

Run these commands from the project root. To see the status of Compose containers, including stopped and one-off containers:

```powershell
docker compose ps --all
```

For the default job started with `docker compose up`, view its output or stop it from another terminal:

```powershell
docker compose logs --follow spark
docker compose stop spark
```

Press Ctrl+C to stop following the logs. To make an individual job started with `docker compose run` easy to identify and stop, give it a name:

```powershell
docker compose run --rm --name spark-job --service-ports spark com.v2maestros.spark.bda.train.YourFirstSparkProgram
```

In another terminal, check that job's status, follow its logs, or stop it:

```powershell
docker ps -a --filter "name=^/spark-job$"
docker logs --follow spark-job
docker stop spark-job
```

The `--rm` option removes the one-off container after it stops. For an already-running one-off job without a custom name, find its container name with `docker compose ps --all` and use that name with `docker logs` or `docker stop`.

To stop and remove the project's Compose containers and network, including MySQL when enabled, run `docker compose --profile mysql down`. This preserves the MySQL data volume and files in the mounted `data` directory.

## MySQL for SparkSQLDemo

The optional Compose MySQL service provides a `demo` database and a `demotable` populated with sample rows. It uses MySQL 5.7 for compatibility with the project's legacy MySQL Connector/J 5.1.6. Both are obsolete and this setup, including its published example credentials, is **for local training only**, not production.

1.  From the project root, start the database and wait for it to be ready:
    
    ```powershell
    docker compose --profile mysql up -d --wait mysql
    ```
    
2.  To run the SQL example in Docker:
    
    ```powershell
    docker compose build
    docker compose run --rm --service-ports spark com.v2maestros.spark.bda.train.SparkSQLDemo
    ```
    
    The job connects to `mysql:3306` on the Compose network. Alternatively, run `SparkSQLDemo` in IntelliJ using the VM options above; the database is exposed to the host only at `127.0.0.1:3307`.
    
3.  Stop the Spark job with Ctrl+C or IntelliJ's Stop button. When finished with MySQL, run `docker compose --profile mysql stop mysql`.
    

MySQL's data is stored in the Compose `mysql-data` volume. The initialization script `dockermysqlinit.sql` and the database/user settings apply only when that volume is first created. Stopping the service preserves its data.

## Other example requirements

-   `SparkStreamingDemo` expects a TCP stream at `localhost:9000`. In Docker, this means the job container itself. The included `SocketServer` uses a machine-specific Windows input path and must be adapted before use.
-   `SparkOperationsDemo` writes `out/auto-data-modified.csv` as a directory and fails if that path already exists. Move or remove a previous output only after checking whether you need it.