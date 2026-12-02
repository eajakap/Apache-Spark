#!/usr/bin/env bash
# Submit a project main class to the Docker Compose standalone Spark cluster.
set -euo pipefail

main_class="com.v2maestros.spark.bda.practice.SparkSQLPractice"
run_options=(--rm --name spark-submit-job --use-aliases)

usage() {
    cat <<'EOF'
Usage: bash scripts/submit-spark-job.sh [--class MAIN_CLASS] [--ui] [-- JOB_ARGS...]

Build and run a Spark job on the Compose master and worker.

Options:
  --class MAIN_CLASS  Fully qualified Java main class (default: SparkSQLPractice).
  --ui                Publish the application UI at http://localhost:4040/jobs/.
  -- JOB_ARGS...      Pass remaining arguments to the application.
  -h, --help          Show this help and exit.

Examples:
  bash scripts/submit-spark-job.sh
  bash scripts/submit-spark-job.sh --class com.v2maestros.spark.bda.apply.CreditCardDefaultersSolution --ui
  bash scripts/submit-spark-job.sh --class com.example.MyJob -- first second

The job runs in the foreground. Stop it with Ctrl+C or, in another terminal,
docker stop spark-submit-job. The master and worker remain running.
If the master shows WAITING, check whether another job holds the worker cores.
EOF
}

while (($#)); do
    case "$1" in
        --class)
            if (($# < 2)) || [[ -z "$2" || "$2" == --* ]]; then
                echo "Error: --class requires a fully qualified class name." >&2
                exit 2
            fi
            main_class=$2
            shift 2
            ;;
        --ui)
            run_options+=(--service-ports)
            shift
            ;;
        --)
            shift
            break
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "Unknown option: $1" >&2
            echo "Use -- before application arguments, or --help for usage." >&2
            exit 2
            ;;
    esac
done

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
# Prevent Git Bash from rewriting container paths passed to Docker.
export MSYS_NO_PATHCONV=1

docker compose --profile cluster up -d --build spark-master spark-worker
docker compose --profile cluster build spark-submit
# The service alias lets worker executors connect back to the driver.
docker compose --profile cluster run "${run_options[@]}" spark-submit \
    --master spark://spark-master:7077 \
    --deploy-mode client \
    --conf spark.driver.host=spark-submit \
    --conf spark.executor.memory=512m \
    --jars /app/mysql-connector-java.jar \
    --class "$main_class" /app/bda.jar "$@"
