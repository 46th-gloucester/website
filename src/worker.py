from workers import asgi, wait_until

from enquiries.routes import app

app.state.wait_until = wait_until
Default = asgi.entrypoint(app)
