# Setup Vitual Envinoment 
python3 -m venv venv
source venv/bin/activate

# Install Apache Airflow
AIRFLOW_VERSION=2.10.2
PYTHON_VERSION="$(python --version | cut -d ' ' -f 2 | cut -d '.' -f 1,2)"
CONSTRAINT_URL="https://raw.githubusercontent.com/apache/airflow/constraints-${AIRFLOW_VERSION}/constraints-${PYTHON_VERSION}.txt"

pip install "apache-airflow==${AIRFLOW_VERSION}" --constraint "${CONSTRAINT_URL}"

# Install Other Requirements
#pip install -r requirements.txt

# Start Airflow Database
airflow db init

airflow users create \
    --username admin \
    --password admin \
    --firstname Herson \
    --lastname Nadalon \
    --role Admin \
    --email mail@mail.com

# Start Airflow webserver and scheduler
echo "To start Airflow, open two separate terminals and run the following commands:

Terminal 1:
    cd 2_dados/desafio/
    source venv/bin/activate
    airflow webserver --port 8080

Terminal 2:
    cd 2_dados/desafio/ 
    source venv/bin/activate 
    airflow scheduler

Once both are running, open http://localhost:8080 in your browser."
