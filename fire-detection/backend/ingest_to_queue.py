"""
Lambda 1: IngestToQueue
-----------------------
Triggered by: API Gateway  POST /ingest
Job         : Validate the fog node payload and forward it to SQS.

Environment variables (set in Lambda console):
  SQS_QUEUE_URL  — the URL of the fire-detection-queue
"""

import json
import os
import boto3

sqs = boto3.client("sqs")
QUEUE_URL = os.environ.get("SQS_QUEUE_URL", "")


def cors_headers():
    return {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "POST,OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
    }


def handler(event, context):
    # Handle CORS pre-flight request
    if event.get("requestContext", {}).get("http", {}).get("method") == "OPTIONS":
        return {"statusCode": 200, "headers": cors_headers(), "body": ""}

    # Parse body (API Gateway sends it as a string)
    body = event.get("body", "{}")
    if isinstance(body, str):
        try:
            body = json.loads(body)
        except json.JSONDecodeError:
            return {
                "statusCode": 400,
                "headers": cors_headers(),
                "body": json.dumps({"error": "invalid JSON"}),
            }

    # Basic validation
    if not body or "readings" not in body:
        return {
            "statusCode": 400,
            "headers": cors_headers(),
            "body": json.dumps({"error": "missing 'readings' in payload"}),
        }

    # Push the entire fog node batch as one SQS message
    sqs.send_message(
        QueueUrl=QUEUE_URL,
        MessageBody=json.dumps(body),
    )

    reading_count = len(body.get("readings", []))
    print(f"[IngestToQueue] Queued {reading_count} readings from fog node '{body.get('fog_node', 'unknown')}'")

    return {
        "statusCode": 200,
        "headers": cors_headers(),
        "body": json.dumps({"status": "queued", "count": reading_count}),
    }
