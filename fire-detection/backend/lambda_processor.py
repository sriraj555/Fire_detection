"""
AWS Lambda handler — triggered by SQS.
Reads batches from the fog node and writes to DynamoDB.

This file is NOT used locally; it is deployed to AWS Lambda.
"""
import json
import os
import boto3

dynamodb = boto3.resource("dynamodb")
TABLE_NAME = os.environ.get("DYNAMODB_TABLE", "fire-detection-readings")


def handler(event, context):
    table = dynamodb.Table(TABLE_NAME)

    with table.batch_writer() as batch:
        for record in event.get("Records", []):
            body = json.loads(record["body"])
            fog_node = body.get("fog_node", "unknown")

            for reading in body.get("readings", []):
                batch.put_item(Item={
                    "sensor_id":    reading["sensor_id"],
                    "timestamp":    reading["timestamp"],
                    "fog_node":     fog_node,
                    "type":         reading["type"],
                    "value":        str(reading["value"]),
                    "unit":         reading["unit"],
                    "alert":        reading.get("alert", "NORMAL"),
                })

    return {"statusCode": 200, "body": "OK"}
