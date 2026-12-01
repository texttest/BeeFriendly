from flask import Flask
import json
from database import Person, engine
from tracing import init_tracer, instrument_database, log_to_span
import os

app = Flask('users')
init_tracer('users', app)
instrument_database(engine)


@app.route("/getPerson/<name>")
def get_person_http(name):
    person = Person.get(name)
    if person is None:
        if name in ["Neonicotinoid", "Insecticide", "DDT"]:
            raise Exception(f"{name}s are not kind to bees.")
        person = Person()
        person.name = name
        person.save()
    else:
        person.description
    response = {
        'name': person.name,
        'title': person.title,
        'description': person.description,
    }
    log_to_span('person', response)
    return json.dumps(response)


if __name__ == "__main__":
    port = 0 if "DYNAMIC_PORTS" in os.environ else 3001
    app.run(port=port)
