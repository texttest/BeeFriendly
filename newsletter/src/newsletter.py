import os
import json
import requests
from flask import Flask
from tracing import init_tracer, log_to_span, set_span_attribute
from flask_cors import CORS, cross_origin


app = Flask('newsletter')
tracer = init_tracer('newsletter', app)
CORS(app)


@app.route("/sayHello/<name>")
@cross_origin()
def say_hello(name):
    person = get_person(name)
    resp = format_greeting(person)
    set_span_attribute('response', resp)
    return resp


def get_person(name):
    with tracer.start_as_current_span('get-person'):
        users_url = os.getenv("USERS_URL", 'http://localhost:3001')
        url = f'{users_url}/getPerson/{name}'
        res = _get(url)
        person = json.loads(res)
        log_to_span('person', {
            'name': person['name'],
            'title': person['title'],
            'description': person['description'],
        })
        return person


def format_greeting(person):
    with tracer.start_as_current_span('format-greeting'):
        greeting_url = os.getenv("GREETING_URL", 'http://localhost:3002')
        url = greeting_url + '/formatGreeting'
        return _get(url, params=person)


def _get(url, params=None):
    r = requests.get(url, params=params)
    assert r.status_code == 200
    return r.text


if __name__ == "__main__":
    port = 0 if "DYNAMIC_PORTS" in os.environ else 3010
    app.run(port=port)
