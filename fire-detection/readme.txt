IoT Fire Detection System — Fog & Edge Computing (H9FECC)
==========================================================

REQUIREMENTS
------------
Python 3.10+

INSTALL
-------
  pip install -r requirements.txt

LOCAL RUN (two terminals)
--------------------------
Terminal 1 — start the backend / dashboard:
  python run_backend.py

Terminal 2 — start the sensors + fog node:
  python main.py            # normal mode
  python main.py --fire     # simulate a fire (all sensors in alert range)

Open http://127.0.0.1:5000 in your browser to see the live dashboard.

PROJECT STRUCTURE
-----------------
sensors/            — 5 mock sensor types (temperature, smoke, CO, flame, humidity)
fog_node/           — virtual fog node (alert engine + batched dispatch)
backend/
  app.py            — Flask REST API + dashboard (local)
  store.py          — in-memory store (replaced by DynamoDB on AWS)
  lambda_processor.py — AWS Lambda handler (SQS → DynamoDB)
  templates/        — dashboard HTML/JS
main.py             — sensor + fog simulation entry point
run_backend.py      — Flask server entry point

AWS DEPLOYMENT (see report for full steps)
------------------------------------------
1. DynamoDB  : aws dynamodb create-table ...
2. SQS       : aws sqs create-queue ...
3. Lambda    : zip + deploy backend/lambda_processor.py, attach SQS trigger
4. API GW    : POST /ingest  →  SQS SendMessage
5. EC2 + ASG : deploy Flask app, sit behind an Application Load Balancer
6. Update BACKEND_URL in fog_node/fog_node.py to the API Gateway endpoint
