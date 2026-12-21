"""Skip the crypto tests on a laptop that has no liboqs-python, but never in CI.

In CI (the CI environment variable is set by GitHub Actions) liboqs is installed, so a missing
`oqs` module must be a loud failure and not a silent skip."""
import importlib.util
import os

if importlib.util.find_spec("oqs") is None and not os.environ.get("CI"):
    collect_ignore_glob = ["test_*.py"]
