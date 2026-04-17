"""
Lambda 3: GetDashboardData
--------------------------
Triggered by: API Gateway  GET /latest | GET /alerts | GET /readings
Job         : Query DynamoDB and return the right data slice to the dashboard.

Routes handled (determined by rawPath):
  GET /latest   — most recent reading per sensor_id  (dict keyed by sensor_id)
  GET /alerts   — last 50 FIRE_ALERT readings         (list, newest first)
  GET /readings — last 200 readings                   (list, newest first)

Environment variables (set in Lambda console):
  DYNAMODB_TABLE — name of the DynamoDB table (default: fire-detection-readings)
"""

import json
import os
import boto3

dynamodb = boto3.resource("dynamodb")
TABLE_NAME = os.environ.get("DYNAMODB_TABLE", "fire-detection-readings")


def cors_headers():
    return {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET,OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
    }


def handler(event, context):
    # Handle CORS pre-flight
    if event.get("requestContext", {}).get("http", {}).get("method") == "OPTIONS":
        return {"statusCode": 200, "headers": cors_headers(), "body": ""}

    # Determine which route was called
    path = event.get("rawPath", event.get("path", "/latest"))

    table = dynamodb.Table(TABLE_NAME)

    # Scan the full table (suitable for assignment-scale data)
    response = table.scan()
    items = response.get("Items", [])

    # Handle DynamoDB pagination (in case table grows large)
    while "LastEvaluatedKey" in response:
        response = table.scan(ExclusiveStartKey=response["LastEvaluatedKey"])
        items.extend(response.get("Items", []))

    # --- Route: /alerts ---
    if path.endswith("/alerts"):
        alerts = [i for i in items if i.get("alert") == "FIRE_ALERT"]
        alerts.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        result = alerts[:50]
        print(f"[GetDashboardData] /alerts → returning {len(result)} alerts")
        return {
            "statusCode": 200,
            "headers": cors_headers(),
            "body": json.dumps(result),
        }

    # --- Route: /latest ---
    elif path.endswith("/latest"):
        # Walk items sorted oldest→newest so later entries overwrite earlier ones
        latest = {}
        for item in sorted(items, key=lambda x: x.get("timestamp", "")):
            latest[item["sensor_id"]] = item
        print(f"[GetDashboardData] /latest → returning {len(latest)} sensor snapshots")
        return {
            "statusCode": 200,
            "headers": cors_headers(),
            "body": json.dumps(latest),
        }

    # --- Route: /readings (default) ---
    else:
        items.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        result = items[:200]
        print(f"[GetDashboardData] /readings → returning {len(result)} readings")
        return {
            "statusCode": 200,
            "headers": cors_headers(),
            "body": json.dumps(result),
        }
