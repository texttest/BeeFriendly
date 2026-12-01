from flask import Flask
import json
from tracing import init_tracer, instrument_database, log_to_span
from database import Flower, engine
from datetime import datetime
import os

app = Flask('flower-service')
init_tracer('flower-service', app)
instrument_database(engine)


@app.route("/getFlower/<name>")
def get_flower_http(name):
    flower = Flower.get(name)
    if flower is None:
        flower = create_flower(name)

    if flower.name == "rhododendron":
        raise Exception("Rhododendron causes a crash! Congratulations, you found a bug.")
    else:
        result = {
            'name': flower.name,
            'flowering_months': flower.flowering_months.split(","),
            'description': flower.description,
        }

    log_to_span('flower', result)
    return json.dumps(result)


def create_flower(name, now=None):
    flower = Flower()
    flower.name = name
    if not now:
        now = datetime.today()
    current_month = now.strftime('%B')
    flower.flowering_months = current_month.lower()
    return flower


if __name__ == "__main__":
    port = 0 if "DYNAMIC_PORTS" in os.environ else 3005
    app.run(port=port)
