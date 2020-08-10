import os
from uuid import uuid4

from core import settings

def upload_to(instance, filename):
    split_filename = filename.split(".")
    ext = split_filename[-1].lower()
    prefix = "files"
    if hasattr(settings, "FILE_DIRECTORY_BY_EXT"):
        for directory, extensions in settings.FILE_DIRECTORY_BY_EXT.items():
            if ext in extensions:
                prefix = directory
                break

    final_dir = os.path.join(prefix, f"{uuid4().hex}.{ext}")
    return final_dir