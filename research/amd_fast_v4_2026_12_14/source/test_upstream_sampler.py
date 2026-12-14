from pathlib import Path
from upstream import get_source,methods,smoke
smoke(methods(get_source(Path(__file__).resolve().parent/'upstream_eval_llada.py')))
