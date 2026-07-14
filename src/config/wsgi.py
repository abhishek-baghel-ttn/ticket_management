"""WSGI config for ticket management project."""

import os
from pathlib import Path

from django.core.wsgi import get_wsgi_application

src_path = Path(__file__).resolve().parent.parent
import sys  # noqa: E402

sys.path.insert(0, str(src_path))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.production")

application = get_wsgi_application()
