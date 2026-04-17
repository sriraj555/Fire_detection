"""
Lambda 4: SimulateLambda
------------------------
Triggered by: API Gateway  POST /simulate/fire | POST /simulate/normal
Job         : Build fake sensor readings and push them into SQS.
              ProcessQueueToDB will then pick them up and write to DynamoDB.

              *** Nothing here writes to DynamoDB directly. ***
              Full flow:
                Dashboard button
                  → API Gateway POST /simulate/{mode}
                  → SimulateLambda  (this file — pushes to SQS)
                  → SQS
                  → ProcessQueueToDB Lambda
                  → DynamoDB

Environment variables (set in Lambda console):
  SQS_QUEUE_URL — the URL of the fire-detection-queue
"""

import json
import os
import random
from datetime import datetime, timezone
import boto3

sqs = boto3.client("sqs")
QUEUE_URL = os.environ.get("SQS_QUEUE_URL", "")

# Sensor value ranges per simulation mode
FIRE_RANGES = {
    "temperature": (60.0,  120.0, "C"),
    "smoke":       (300.0, 900.0, "ppm"),
    "co_gas":      (100.0, 400.0, "ppm"),
    "flame":       (1,     1,     "bool"),
    "humidity":    (10.0,  25.0,  "%RH"),
}

NORMAL_RANGES = {
    "temperature": (18.0, 30.0, "C"),
    "smoke":       (0.0,  50.0, "ppm"),
    "co_gas":      (0.0,  9.0,  "ppm"),
    "flame":       (0,    0,    "bool"),
    "humidity":    (40.0, 70.0, "%RH"),
}


def cors_headers():
    return {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "POST,OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
    }


def handler(event, context):
    # Handle CORS pre-flight
    if event.get("requestContext", {}).get("http", {}).get("method") == "OPTIONS":
        return {"statusCode": 200, "headers": cors_headers(), "body": ""}

    # Decide mode from the route path
    path = event.get("rawPath", event.get("path", ""))
    mode = "fire" if path.endswith("/fire") else "normal"
    ranges = FIRE_RANGES if mode == "fire" else NORMAL_RANGES
    alert_status = "FIRE_ALERT" if mode == "fire" else "NORMAL"

    # Build the readings list
    ts = datetime.now(timezone.utc).isoformat()
    readings = []
    for sensor_type, (lo, hi, unit) in ranges.items():
        value = round(random.uniform(lo, hi), 2) if lo != hi else lo
        readings.append({
            "sensor_id": f"{sensor_type[:5]}-01",
            "timestamp": ts,
            "type":      sensor_type,
            "value":     value,
            "unit":      unit,
            "alert":     alert_status,
        })

    # Wrap in the same fog node payload shape that ProcessQueueToDB expects
    payload = {
        "fog_node":      "simulate-endpoint",
        "dispatched_at": ts,
        "count":         len(readings),
        "readings":      readings,
    }

    # Push to SQS — ProcessQueueToDB will handle the DynamoDB write
    sqs.send_message(
        QueueUrl=QUEUE_URL,
        MessageBody=json.dumps(payload),
    )

    print(f"[SimulateLambda] Queued {len(readings)} '{alert_status}' readings via SQS")
    return {
        "statusCode": 200,
        "headers": cors_headers(),
        "body": json.dumps({"status": "queued", "mode": alert_status, "count": len(readings)}),
    }
