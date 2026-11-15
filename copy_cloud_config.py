from pathlib import Path

try:
    Import("env")
    PROJECT_ROOT = Path(env.subst("$PROJECT_DIR"))
except Exception:
    PROJECT_ROOT = Path(__file__).resolve().parent

SOURCE = PROJECT_ROOT / "include" / "CloudConfig.example.h"
TARGET = PROJECT_ROOT / "include" / "CloudConfig.h"

if not TARGET.exists() and SOURCE.exists():
    TARGET.write_text(SOURCE.read_text(encoding="utf-8"), encoding="utf-8")
elif not TARGET.exists() and not SOURCE.exists():
    raise FileNotFoundError(
        "Missing include/CloudConfig.example.h. Create it based on the sample template before building."
    )
