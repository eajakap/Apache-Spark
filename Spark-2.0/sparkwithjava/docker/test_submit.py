import contextlib
import io
import os
import subprocess
import sys
import unittest
from unittest import mock

import submit


class SubmitTests(unittest.TestCase):
    def test_discovers_runnable_jobs(self):
        jobs = submit.discover_jobs()
        self.assertIn("com.jobreadyprogrammer.spark.Application", jobs["project1"])
        self.assertIn("com.jobreadyprogrammer.spark.MapAndReduceRddApp", jobs["project8"])
        self.assertNotIn("com.jobreadyprogrammer.spark.FlatMapAndFilterRddApp", jobs["project8"])

    def test_submits_job_with_arguments(self):
        argv = ["submit.py", "project8", "com.jobreadyprogrammer.spark.MapAndReduceRddApp", "--", "first", "second"]
        with mock.patch.object(sys, "argv", argv), \
                mock.patch.dict(os.environ, {"POSTGRES_PASSWORD": "test"}), \
                mock.patch.object(submit.subprocess, "run") as run:
            self.assertEqual(submit.main(), 0)
        self.assertEqual(run.call_count, 3)
        command = run.call_args.args[0]
        self.assertEqual(command[-3:], ["spark-submit", "first", "second"])
        self.assertEqual(run.call_args.kwargs["env"]["PROJECT"], "project8")
        self.assertEqual(run.call_args.kwargs["env"]["JOB_CLASS"], argv[2])

    def test_propagates_docker_failure(self):
        with mock.patch.object(sys, "argv", ["submit.py", "project1"]), \
                mock.patch.dict(os.environ, {"POSTGRES_PASSWORD": "test"}), \
                mock.patch.object(submit.subprocess, "run",
                                  side_effect=subprocess.CalledProcessError(7, "docker")):
            self.assertEqual(submit.main(), 7)

    def test_rejects_non_runnable_class(self):
        with mock.patch.object(sys, "argv", ["submit.py", "project8", "invalid"]), \
                contextlib.redirect_stderr(io.StringIO()), \
                self.assertRaises(SystemExit) as error:
            submit.main()
        self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
