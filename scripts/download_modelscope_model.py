from __future__ import annotations

import os
from pathlib import Path

from modelscope import snapshot_download

model_id = os.getenv("MODELSCOPE_MODEL_ID", "Qwen/Qwen3.5-0.8B")
cache_dir = os.getenv("MODELSCOPE_CACHE", str(Path("models/modelscope").resolve()))
revision = os.getenv("MODELSCOPE_REVISION")
kwargs = {"model_id": model_id, "cache_dir": cache_dir}
if revision:
    kwargs["revision"] = revision
path = snapshot_download(**kwargs)
print(path)
