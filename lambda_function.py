import json
import os
import uuid
from datetime import datetime, timezone

import boto3

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("dbforForm")


def response(status_code, message):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*"
        },
        "body": json.dumps({"message": message})
    }


def lambda_handler(event, context):
    try:
        body = event.get("body") or "{}"

        if isinstance(body, str):
            data = json.loads(body)
        else:
            data = body

        name = data.get("name", "").strip()
        email = data.get("email", "").strip()
        message = data.get("message", "").strip()

        if not name or not email or not message:
            return response(
                400, "Name, email and message are required."
            )

        if len(name) > 100 or len(email) > 254 or len(message) > 5000:
            return response(400, "One or more fields are too long.")

        item = {
            "submissionId": str(uuid.uuid4()),
            "name": name,
            "email": email,
            "message": message,
            "submittedAt": datetime.now(timezone.utc).isoformat()
        }

        table.put_item(Item=item)

        return response(201, "Your message was submitted successfully.")

    except (json.JSONDecodeError, AttributeError, TypeError):
        return response(400, "Invalid request data.")

    except Exception as e:
        print(f"ERROR TYPE: {type(e).__name__}")
        print(f"ERROR DETAILS: {str(e)}")

        return response(500, "Unable to save your message.")
