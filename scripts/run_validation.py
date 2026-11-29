"""Runs the environment check and full test suite, and writes a timestamped
validation log to experiments/validation_log/ — the "Research Validation and
Experiment Reporting" record for reproducibility.

Run with: python scripts/run_validation.py
"""

import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPORT_DIR = Path("experiments/validation_log")


def run(cmd: list[str]) -> tuple[int, str]:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return proc.returncode, proc.stdout + proc.stderr


def main() -> int:
    env_code, env_output = run([sys.executable, "scripts/env_check.py"])
    test_code, test_output = run([sys.executable, "-m", "pytest", "tests/", "-v"])

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_path = REPORT_DIR / f"validation_{stamp}.md"

    content = f"""# CleanSight validation log — {stamp}

## Environment check (exit code {env_code})

```
{env_output.strip()}
```

## Test suite (exit code {test_code})

```
{test_output.strip()}
```

## Overall result

{"PASS" if env_code == 0 and test_code == 0 else "FAIL"}
"""
    out_path.write_text(content, encoding="utf-8")
    print(f"Wrote validation log to {out_path}")
    print("Overall:", "PASS" if env_code == 0 and test_code == 0 else "FAIL")

    return 0 if (env_code == 0 and test_code == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
