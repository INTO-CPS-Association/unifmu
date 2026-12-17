import errno
import os
import shutil
import unittest
from unittest.mock import patch

import fmu_tests


class TemporaryFmuDirectoryTests(unittest.TestCase):
    def test_retries_directory_not_empty(self):
        attempts = 0

        def remove(directory):
            nonlocal attempts
            attempts += 1
            if attempts == 1:
                raise OSError(errno.ENOTEMPTY, "backend still writing", directory)
            shutil.rmtree(directory)

        with patch.object(fmu_tests, "rmtree", side_effect=remove), \
             patch.object(fmu_tests, "sleep"):
            with fmu_tests.temporary_fmu_directory() as directory:
                self.assertTrue(os.path.isdir(directory))

        self.assertEqual(attempts, 2)
        self.assertFalse(os.path.exists(directory))

    def test_reports_cleanup_failure_after_deadline(self):
        with patch.object(fmu_tests, "rmtree", side_effect=OSError(errno.ENOTEMPTY, "busy")), \
             patch.object(fmu_tests, "monotonic", side_effect=[0, 11]):
            try:
                with self.assertRaises(OSError):
                    with fmu_tests.temporary_fmu_directory() as directory:
                        pass
            finally:
                shutil.rmtree(directory)

    def test_reports_unexpected_cleanup_failure_immediately(self):
        with patch.object(fmu_tests, "rmtree", side_effect=OSError(errno.EIO, "I/O failure")), \
             patch.object(fmu_tests, "sleep") as sleep:
            try:
                with self.assertRaises(OSError):
                    with fmu_tests.temporary_fmu_directory() as directory:
                        pass
            finally:
                shutil.rmtree(directory)
        sleep.assert_not_called()


if __name__ == "__main__":
    unittest.main()
