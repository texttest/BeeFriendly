Bee Friendly
=============

This application uses a microservices architecture. You can use it to try out testing techniques.

Starting all the services
-------------------------

Use a different command window for each one. 

## Front end

This is a Vue.js application. First install the needed npm modules:

	cd bee-friendly-ui
	npm install 
	
Then start the server:

	npm run dev

Then open a browser on localhost:3000
	

## Garden Scorer, Users etc

There are several python flask applications, named:

- flowers
- garden_scorer
- greeting
- newsletter
- users

First create a virtual environment with all the Python dependencies, in the same folder as this README
(any current Python 3 will do):

	python3 -m venv venv
	venv/bin/pip install -r requirements.txt      # on Windows: venv\Scripts\pip install -r requirements.txt

Then, with the virtual environment activated, start each one, named $SERVICE_NAME, in a separate window like this:

	cd $SERVICE_NAME/src
	python3 -m $SERVICE_NAME

## Jaeger tracing

The services are traced with [OpenTelemetry](https://opentelemetry.io/) and send their spans with OTLP over HTTP
to `http://localhost:4318`, which Jaeger accepts directly. Download and run jaeger using docker:

	docker run -d --name jaeger \
	    -p 16686:16686 \
	    -p 4318:4318 \
	    jaegertracing/jaeger:latest

Alternatively, download the jaeger binary for your platform from the [jaeger website](https://www.jaegertracing.io/download/),
unpack it and run `jaeger` with no arguments.

Then navigate to the [jaeger application](http://localhost:16686/).

You can change where the spans go with the standard OpenTelemetry environment variables, set before starting a service:

- `OTEL_EXPORTER_OTLP_ENDPOINT` - where to send spans (default `http://localhost:4318`)
- `OTEL_TRACES_EXPORTER` - `otlp` (the default), `console` to print spans to the terminal, or `none` to turn tracing output off

## databases

Install [MariaDB](https://mariadb.org/download). (The following instructions are for ec2 linux 2)

    sudo yum install mysql mariadb-server
    sudo systemctl start mariadb

Create the databases using the scripts in these services:

- flowers
- users

For each one:

    cd $SERVICE_NAME
    mysql -u root < database.sql
    

## Testing it

When everything is started you should be able to open a browser on [http://localhost:3000](http://localhost:3000) and use the application. 
You should be able to see tracing in [jaeger](http://localhost:16686/).

### Unit tests

The flowers and garden_scorer services have pytest unit tests. Run them from the service folder:

	cd $SERVICE_NAME
	PYTHONPATH=src python3 -m pytest test

### TextTest

The texttest tests drive the user interface with Selenium and Chrome. If Chrome isn't installed, Selenium downloads
a copy for testing the first time it runs. Pages are compared using html2ascii from
[uitext](https://github.com/texttest/uitext), which `requirements.txt` installs into the virtual environment.

Open texttest in the same folder as this README:

    texttest
    
Before the tests will pass you will need to start all the services.

#### Users service tests

The users service has its own TextTest suite in `users/test`. Each test gets a private copy of the database,
starts the users service on a free port against it, looks up one person, and records the response, the
service log and any changes to the database. Only MariaDB needs to be running, with the `master` database
that `users/database.sql` creates, plus a MySQL or MariaDB ODBC driver, which [dbtext](https://pypi.org/project/dbtext/) uses.
Open it with the `users` folder as TextTest's home:

    texttest -d users

The test data is in `users/test/db_tables`. To refresh it from the real `users` database, run
`python dump_db.py` from `users/test` with the virtual environment activated.

