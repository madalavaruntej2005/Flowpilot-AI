import sys
from pathlib import Path
import pkgutil

# Ensure root directory is in sys.path
_ROOT_DIR = Path(__file__).resolve().parent.parent.parent
_ROOT_STR = str(_ROOT_DIR)
_ROOT_AI_ENGINE = str(_ROOT_DIR / "ai_engine")

if _ROOT_STR not in sys.path:
    sys.path.insert(0, _ROOT_STR)

__path__ = pkgutil.extend_path(__path__, __name__)
if _ROOT_AI_ENGINE not in __path__:
    __path__.append(_ROOT_AI_ENGINE)
