import json
from typing import Any


def safe_json_dumps(obj: Any) -> str:
    """Serialize object to JSON string, handling numpy types."""
    import numpy as np

    class NumpyEncoder(json.JSONEncoder):
        def default(self, o: Any) -> Any:
            if isinstance(o, np.integer):
                return int(o)
            if isinstance(o, np.floating):
                return float(o)
            if isinstance(o, np.ndarray):
                return o.tolist()
            return super().default(o)

    return json.dumps(obj, cls=NumpyEncoder)


def safe_json_loads(s: str | None) -> Any:
    """Parse JSON string, returning empty dict/list on failure."""
    if not s:
        return {}
    try:
        return json.loads(s)
    except (json.JSONDecodeError, TypeError):
        return {}
