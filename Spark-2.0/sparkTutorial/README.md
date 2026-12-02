# Spark Tutorial

Java examples and exercises for James Lee's Apache Spark course. The project covers RDDs, pair RDDs, Spark SQL, accumulators, and broadcast variables. Many exercises have a `Problem` class with instructions and a corresponding `Solution` class.

## Set up the environment

1. Install a **JDK 8** and set `JAVA_HOME` to its installation directory. The project targets Java 8 and uses Spark Core 2.0.0 and Spark SQL 2.1.0.
2. Clone this repository and open its root directory. The Gradle wrapper downloads Gradle and the project dependencies on first use; a separate Gradle installation is not required.
3. If using IntelliJ IDEA, open the repository as a Gradle project and set the project SDK and Gradle JVM to JDK 8.

On Windows, examples that write files may also need Hadoop's Windows utilities. Obtain a trusted `winutils.exe` compatible with Hadoop 2.2.0 and place it in a Hadoop directory's `bin` folder, for example `C:\hadoop\bin\winutils.exe`. Set `HADOOP_HOME` to `C:\hadoop` before starting IntelliJ, or add `-Dhadoop.home.dir=C:\hadoop` to the run configuration's **VM options**. Use your actual Hadoop directory in place of `C:\hadoop`.

## Set up, run, and test in IntelliJ IDEA

1. Install IntelliJ IDEA and JDK 8. Choose **File → Open**, select the repository root, and open it as a Gradle project. Allow Gradle to import the project and download its dependencies.
2. Open **File → Project Structure → Project** and select JDK 8 as the **Project SDK**. Under **Settings → Build, Execution, Deployment → Build Tools → Gradle**, select JDK 8 as the **Gradle JVM** and use the Gradle wrapper.
3. Open `src/main/java/com/sparkTutorial/rdd/count/CountExample.java`. Click the green run icon beside `main` and choose **Run 'CountExample.main()'**.
4. In the **Run** tool window, check for `Count: 7` and counts of 2 for both `spark` and `hadoop`. This is a manual smoke test; the project does not currently have automated test sources.
5. To run other examples, open their class and run its `main` method. Under **Run → Edit Configurations**, check that the working directory is the repository root so relative `in/` and `out/` paths resolve correctly.
6. On Windows, for examples that write output, configure `HADOOP_HOME` or add `-Dhadoop.home.dir=C:\hadoop` under **Modify options → Add VM options** in the run configuration, as described above. If an output directory already exists, remove or rename only that example's directory before rerunning, if its contents are no longer needed.

To run the Gradle test task in IntelliJ, open the **Gradle** tool window and run **Tasks → verification → test**, or run `.\gradlew.bat test` in the IDE terminal (use `./gradlew test` on macOS or Linux). Gradle currently reports `NO-SOURCE`; after tests and dependencies are added, individual test methods can be run with the gutter icon or with the `--tests` command below.

## Build

Run from the repository root:

```powershell
.\gradlew.bat build
```

On macOS or Linux, use `./gradlew build`. The `jar` task also creates the dependency-inclusive `build/libs/StackOverFlowSurvey-spark.jar`, with `com.sparkTutorial.sparkSql.StackOverFlowSurvey` as its main class.

## Run and test

The examples are standalone Java programs and run Spark locally. In IntelliJ, open an example class and run its `main` method. Set the run configuration's working directory to the repository root: examples read the supplied data from `in/` and some write results to `out/`.

For a quick smoke test, run `com.sparkTutorial.rdd.count.CountExample`. Its console output should include `Count: 7`, with counts of 2 for both `spark` and `hadoop`.

To run the Gradle test task:

```powershell
.\gradlew.bat test
```

There are currently no automated test sources or test dependencies, so Gradle reports `NO-SOURCE`. Once tests are added and configured, run a single test with:

```powershell
.\gradlew.bat test --tests "fully.qualified.TestClass.testMethod"
```

On macOS or Linux, replace `.\gradlew.bat` with `./gradlew`. For examples using `saveAsTextFile`, Spark creates a directory at the output path and will not overwrite it. Before rerunning, remove or rename only that example's output directory if its contents are no longer needed; failed runs can also leave partial output behind.

## Run Spark jobs with Docker Compose

The Compose service runs `spark-submit` inside a Java 8 container. It uses the project's dependency-inclusive JAR and Spark 2.1.0 submission scripts, rather than a standard Spark distribution with incompatible Scala libraries. The examples configure their own local Spark master; this setup does not start a Spark cluster. Windows `winutils.exe` is not needed inside the Linux container.

1. Install Docker Desktop (or Docker Engine with the Compose plugin) and start it. Install JDK 8 as described above; the JAR is built on the host. Docker and Gradle need network access on their first run to download the image, Spark scripts, and dependencies.
2. From the repository root, build the JAR and make sure the output directory exists:

   ```powershell
   .\gradlew.bat jar
   New-Item -ItemType Directory -Force out
   ```

   On macOS or Linux, run `./gradlew jar` and `mkdir -p out` instead.

3. Build the container image and run the default smoke test:

   ```powershell
   docker compose -f docker.compose.yml run --build --rm spark
   ```

   The console output should include `Count: 7`, with counts of 2 for both `spark` and `hadoop`.

4. To run another example, override the default submission arguments with its fully qualified class name and the JAR path. For example:

   ```powershell
   docker compose -f docker.compose.yml run --rm spark --class com.sparkTutorial.sparkSql.HousePriceSolution /opt/spark/jars/StackOverFlowSurvey-spark.jar
   ```

   Replace the class name to run a different example. Add application arguments after the JAR path if an example accepts them.

The repository's `in/` directory is mounted read-only at `/workspace/in`; results written to `/workspace/out` appear in the host's `out/` directory. For example, `com.sparkTutorial.pairRdd.create.PairRddFromTupleList` writes to `out/pair_rdd_from_tuple_list`. Before rerunning a file-writing example, remove or rename its output directory if it is no longer needed. Rebuild the JAR after changing Java code; the next container run uses the updated JAR.

### Monitor a job in the Spark UI

1. Follow the Docker setup and build steps above. Make sure port 4040 is free on your computer.
2. Start a job with `--service-ports` to publish the Spark UI port:

   ```powershell
   docker compose -f docker.compose.yml run --service-ports --rm spark --class com.sparkTutorial.sparkSql.HousePriceSolution /opt/spark/jars/StackOverFlowSurvey-spark.jar
   ```

3. While the application is running, open [http://localhost:4040](http://localhost:4040). Use the **Jobs** and **Stages** tabs to inspect progress, task details, and failures; the **SQL** tab shows SQL query execution when available.

The UI is available only while the application is running. These examples can finish quickly, so open the page promptly; this setup does not include a Spark History Server for viewing completed applications. Only one container can publish a given host port at a time.

If port 4040 is already in use, choose another host port before running the command in step 2. For example, in PowerShell run `$env:SPARK_UI_PORT = "4041"` (on macOS or Linux, run `export SPARK_UI_PORT=4041`), then open `http://localhost:4041`. The container still uses port 4040 internally.

More courses from James and Tao: https://www.level-up.one/courses/
