import pickle
import subprocess
import requests
import yaml


def demo(user_cmd: str, raw_yaml: str, blob: bytes):
    # ruleid: python-subprocess-shell-true
    subprocess.run(user_cmd, shell=True, check=True)

    # ok: python-subprocess-shell-true
    subprocess.run(["echo", "ok"], shell=False, check=True)

    # ruleid: python-unsafe-yaml-load
    yaml.load(raw_yaml)

    # ok: python-unsafe-yaml-load
    yaml.load(raw_yaml, Loader=yaml.SafeLoader)

    # ruleid: python-pickle-loads
    pickle.loads(blob)

    # ruleid: python-requests-verify-false
    requests.get("https://example.com", verify=False)
