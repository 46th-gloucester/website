from workers import asgi

from enquiries import app

Default = asgi.entrypoint(app)
