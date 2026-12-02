#!/usr/bin/env python3
"""Build and submit a repository example to the Docker Spark cluster."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parent.parent


def discover_jobs():
    jobs = {}
    for project in sorted(ROOT.glob("project[1-9]")):
        classes = []
        for source in sorted((project / "src" / "main" / "java").rglob("*.java")):
            text = source.read_text(encoding="utf-8")
            package = re.search(r"^\s*package\s+([\w.]+)\s*;", text, re.MULTILINE)
            if package and re.search(r"\bpublic\s+static\s+void\s+main\s*\(", text):
                classes.append(package.group(1) + "." + source.stem)
        jobs[project.name] = classes
    return jobs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="list projects and runnable classes")
    parser.add_argument("project", nargs="?", help="project1 through project9")
    parser.add_argument("job_class", nargs="?", help="fully qualified Java main class")
    parser.add_argument("job_args", nargs=argparse.REMAINDER, help="arguments passed to the job")
    args = parser.parse_args()
    jobs = discover_jobs()
    if args.list:
        for project, classes in jobs.items():
            for name in classes:
                print("{}  {}".format(project, name))
        return 0
    if args.project not in jobs:
        parser.error("select an existing project; use --list to see available jobs")
    default_class = "com.jobreadyprogrammer.spark.Application"
    job_class = args.job_class or default_class
    if job_class not in jobs[args.project]:
        parser.error("class {} has no main method in {}; use --list".format(job_class, args.project))
    if not os.environ.get("POSTGRES_PASSWORD"):
        parser.error("set POSTGRES_PASSWORD before starting Compose")

    env = os.environ.copy()
    env["PROJECT"] = args.project
    env["JOB_CLASS"] = job_class
    job_args = args.job_args
    if job_args and job_args[0] == "--":
        job_args = job_args[1:]
    commands = [
        ["docker", "compose", "build", "spark"],
        ["docker", "compose", "up", "-d", "postgres", "spark-master", "spark-worker"],
        ["docker", "compose", "run", "--rm", "--service-ports", "spark-submit"] + job_args,
    ]
    try:
        for command in commands:
            subprocess.run(command, cwd=str(ROOT), env=env, check=True)
    except FileNotFoundError:
        print("Docker executable not found", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as error:
        return error.returncode if error.returncode > 0 else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
