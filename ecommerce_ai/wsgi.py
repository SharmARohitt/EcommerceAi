"""WSGI config for ecommerce_ai project."""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce_ai.settings')
application = get_wsgi_application()
