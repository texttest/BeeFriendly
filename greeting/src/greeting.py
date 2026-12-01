from flask import Flask
from flask import request
from opentelemetry import baggage
from tracing import init_tracer
import os

app = Flask('greeting')
tracer = init_tracer('greeting', app)


@app.route("/formatGreeting")
def handle_format_greeting():
    name = request.args.get('name')
    title = request.args.get('title')
    descr = request.args.get('description')
    return format_greeting(
        name=name,
        title=title,
        description=descr,
    )


def format_greeting(name, title, description):
    with tracer.start_as_current_span('format-greeting'):
        greeting = baggage.get_baggage('greeting') or 'Hello'
        greeting += ', '
        if title:
            greeting += title + ' '
        greeting += name + '!'
        if description:
            greeting += ' ' + description + " is my favourite!"
        return greeting


if __name__ == "__main__":
    port = 0 if "DYNAMIC_PORTS" in os.environ else 3002
    app.run(port=port)
