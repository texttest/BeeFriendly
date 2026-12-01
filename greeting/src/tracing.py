"""
OpenTelemetry tracing setup shared by all the Bee Friendly services.

Each service keeps an identical copy of this file next to its own code.

Spans are sent with OTLP over HTTP, which Jaeger accepts directly. Configure with the
standard OpenTelemetry environment variables, for example:

    OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318   (the default)
    OTEL_TRACES_EXPORTER=otlp | console | none           (default: otlp)
"""
import os

from opentelemetry import baggage, trace
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter


def init_tracer(service, app=None):
    """Set up tracing for this service and return a tracer to create spans with.

    If a Flask app is given, every request it handles gets its own span, continuing
    the trace from the caller. Outgoing calls made with 'requests' are traced too.
    """
    provider = TracerProvider(resource=Resource.create({SERVICE_NAME: service}))
    exporter = _create_exporter()
    if exporter is not None:
        provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)

    RequestsInstrumentor().instrument()
    if app is not None:
        FlaskInstrumentor().instrument_app(app)
    return trace.get_tracer(service)


def instrument_database(engine):
    """Trace the SQL statements this SQLAlchemy engine runs."""
    from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
    SQLAlchemyInstrumentor().instrument(engine=engine)


def log_to_span(name, fields):
    """Record some values as an event on the current span (OpenTracing's log_kv)."""
    trace.get_current_span().add_event(name, _as_attributes(fields))


def set_span_attribute(key, value):
    """Set a value on the current span (OpenTracing's set_tag)."""
    trace.get_current_span().set_attribute(key, value)


def parse_baggage():
    """Copy the 'session' and 'request' baggage items, if the caller sent any in a
    W3C 'baggage' header, onto the current span so they can be searched for."""
    session_id = baggage.get_baggage("session")
    if session_id:
        set_span_attribute("garden-session", session_id)
    request_id = baggage.get_baggage("request")
    if request_id:
        set_span_attribute("quizz-request", request_id)


def _create_exporter():
    exporter_name = os.getenv("OTEL_TRACES_EXPORTER", "otlp").strip().lower()
    if exporter_name == "none":
        return None
    if exporter_name == "console":
        return ConsoleSpanExporter()
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    return OTLPSpanExporter()


def _as_attributes(fields):
    # Span attributes can't be None, and lists must hold simple values
    return {key: value for key, value in fields.items() if value is not None}
