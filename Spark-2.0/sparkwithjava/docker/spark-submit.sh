#!/bin/sh
set -eu

exec /opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 \
  --deploy-mode client \
  --class "$JOB_CLASS" \
  --conf "spark.driver.host=$(hostname -i)" \
  --conf 'spark.driver.extraClassPath=/app/target/cluster-dependency/*' \
  --conf 'spark.executor.extraClassPath=/app/target/cluster-dependency/*' \
  --conf spark.executor.memory=512m \
  --conf spark.cores.max=2 \
  /app/target/job.jar "$@"
