"""
Lambda 2: ProcessQueueToDB
--------------------------
Triggered by: SQS (fire-detection-queue)
Job         : Read each batched fog node message and write every reading
              into DynamoDB.

Environment variables (set in Lambda console):
  DYNAMODB_TABLE — name of the DynamoDB table (default: fire-detection-readings)
"""

import json
import os
import boto3

dynamodb = boto3.resource("dynamodb")
TABLE_NAME = os.environ.get("DYNAMODB_TABLE", "fire-detection-readings")


def handler(event, context):
    table = dynamodb.Table(TABLE_NAME)
    total_written = 0

    with table.batch_writer() as batch:
        for record in event.get("Records", []):
            # Each SQS record body is the full fog node JSON payload
            try:
                body = json.loads(record["body"])
            except (json.JSONDecodeError, KeyError) as exc:
                print(f"[ProcessQueueToDB] Skipping malformed record: {exc}")
                continue

            fog_node = body.get("fog_node", "unknown")

            for reading in body.get("readings", []):
                batch.put_item(Item={
                    "sensor_id":  reading["sensor_id"],
                    "timestamp":  reading["timestamp"],
                    "fog_node":   fog_node,
                    "type":       reading["type"],
                    "value":      str(reading["value"]),   # DynamoDB needs consistent types
                    "unit":       reading["unit"],
                    "alert":      reading.get("alert", "NORMAL"),
                })
                total_written += 1

    print(f"[ProcessQueueToDB] Wrote {total_written} readings to DynamoDB table '{TABLE_NAME}'")
    return {"statusCode": 200, "body": f"Wrote {total_written} readings"}
