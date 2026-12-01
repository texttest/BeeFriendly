import os

# Unit tests don't need a tracing backend, so don't try to send spans anywhere
os.environ.setdefault("OTEL_TRACES_EXPORTER", "none")
