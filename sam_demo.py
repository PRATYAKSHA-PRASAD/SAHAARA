"""Check the fictional Match fixture, then open a temporary SAM-backed demo."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8786)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    sam = shutil.which("sam")
    if not sam:
        sys.exit("Install AWS SAM CLI and start Docker in this environment, or use python app.py --fresh.")
    env = dict(os.environ, SAM_CLI_TELEMETRY="0", AWS_EC2_METADATA_DISABLED="true", SAHAARA_SAM="1")
    result = subprocess.run([sam, "local", "invoke", "Match", "-e", "event.json"],
                            cwd=root, env=env, stdout=subprocess.PIPE, text=True)
    if result.returncode:
        sys.exit("Match failed. Check the Docker engine, SAM CLI and the local runtime image.")
    print(result.stdout.strip(), flush=True)
    if json.loads(result.stdout) != {"partner": 2, "km": 2.05}:
        sys.exit("Unexpected Match result. Check event.json before continuing.")
    if not args.check_only:
        sys.exit(subprocess.call([sys.executable, "-B", "app.py", "--fresh", "--port", str(args.port)],
                                 cwd=root, env=env))


if __name__ == "__main__":
    main()
