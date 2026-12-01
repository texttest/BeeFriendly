import json
import os
import requests
from flask import Flask, jsonify
from flask import request
from tracing import init_tracer, parse_baggage, set_span_attribute
from flask_cors import CORS, cross_origin

app = Flask('garden-scorer')
tracer = init_tracer('garden-scorer', app)
CORS(app)


@app.route("/flower_scorer", methods=['GET', 'POST'])
@cross_origin()
def flower_scorer():
    #parse_baggage()
    if request.method == 'POST':
        params = json.loads(request.data)
        print(f"got form data {params.keys()}")
        garden_size = params['selected_garden_size']
        flowers = params['selected_flowers']
        score = calculate_score(garden_size, flowers)
        set_span_attribute('response', score)
        return jsonify({"score": score})


def fetch_flowering_months(flowers):
    flowering_months = set()
    flowers_url = os.getenv("FLOWERS_URL", 'http://localhost:3005')
    for flower in flowers:
        json_object = _get(f'{flowers_url}/getFlower/{flower}').json()
        flowering_months = flowering_months.union(json_object["flowering_months"])

    return flowering_months


def _get(url, params=None):
    r = requests.get(url, params=params)
    assert r.status_code == 200
    return r


def calculate_score(garden_size, flowers):
    with tracer.start_as_current_span('calculate-score'):
        if len(flowers) == 0:
            return f"Our furry flying friends will be disappointed! You should plant some more flowers in your {garden_size} garden."

        if garden_size == "windowbox":
            return f"Top marks! Bees love your windowbox."
        else:
            flowering_months = fetch_flowering_months(flowers)
            if "july" not in flowering_months and "august" not in flowering_months:
                return f"Good work! Your garden would be even more friendly if you planted some flowers that bloom in " + get_months(flowering_months)
            else:
                return f"Top marks! Bees love your {garden_size} garden."



def get_months(flowering_months):
    return "July and August"

if __name__ == "__main__":
    port = 0 if "DYNAMIC_PORTS" in os.environ else 3004
    app.run(port=port)
