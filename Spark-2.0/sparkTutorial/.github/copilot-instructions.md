# Repository guide

This repository contains the Java examples for James Lee's Apache Spark course. It is a collection of independent programs, not a single service: each example has its own `main` method and typically starts Spark in local mode.

## Build and run

- Use the Gradle wrapper (7.6.6). On Windows, run `.\gradlew.bat build` from the repository root; the project targets Java 8 and depends on Spark Core 2.0.0 and Spark SQL 2.1.0 for Scala 2.10.
- `.\gradlew.bat test` runs the test task. There are currently no test sources or test dependencies. Once tests are added, target one with `.\gradlew.bat test --tests "fully.qualified.TestClass.testMethod"`.
- Run individual examples through an IDE Java Application configuration using the desired main class and the repository root as the working directory. Many examples use relative `in/` and `out/` paths.
- `.\gradlew.bat jar` creates the dependency-inclusive `build\libs\StackOverFlowSurvey-spark.jar`, whose manifest runs `com.sparkTutorial.sparkSql.StackOverFlowSurvey`. It is not a general launcher for all examples.
- On Windows, Hadoop's local file output may require a compatible `winutils.exe` in `%HADOOP_HOME%\bin` and either `HADOOP_HOME` or the JVM option `-Dhadoop.home.dir=<Hadoop directory>`. The current resolved Hadoop version is 2.2.0.

## Structure and conventions

- `rdd` demonstrates basic `JavaRDD` transformations and actions; `pairRdd` covers key/value operations using `JavaPairRDD` and Scala `Tuple2`; `sparkSql` demonstrates DataFrames, typed Datasets and conversion from RDDs. `advanced` contains accumulator and broadcast examples, including versions with and without broadcast for comparison.
- Many exercises pair a `*Problem` class, containing the exercise description and expected output, with a corresponding `*Solution` class. Preserve that teaching relationship and check both when changing an exercise.
- Inputs are checked into `in/`. RDD examples commonly parse CSV-like rows with `Utils.COMMA_DELIMITER`, which avoids splitting commas inside quoted fields; use `split(..., -1)` where trailing empty columns matter. Spark SQL examples generally use the CSV reader with a header and explicitly cast numeric columns.
- Many examples write with `saveAsTextFile` to a directory under `out/`, even when the path ends in `.text`. Spark refuses to overwrite an existing output directory, and failed jobs can leave partial directories. Inspect and remove only the relevant output when rerunning; `out/` and `build/` are ignored by Git.
- Examples set their own `local`, `local[n]`, or `local[*]` master, rather than relying on a shared application configuration. Preserve the example's intended parallelism and output behavior when modifying it.
