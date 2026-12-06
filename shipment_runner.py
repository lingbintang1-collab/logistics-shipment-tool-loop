"""Run one shipment tool-calling loop against an OpenAI-compatible endpoint."""

import json
import os
from typing import Any

from openai import OpenAI

from shipment_service import ProofOfDelivery, ShipmentEvent, tool_result


def inspect_shipment(shipment_id: str, state: str, event_code: str) -> dict[str, str]:
    event = ShipmentEvent(shipment_id, state, event_code)  # type: ignore[arg-type]
    proof = ProofOfDelivery(shipment_id, f"{shipment_id}/pod.pdf") if state == "delivered" else None
    return tool_result(event, proof)


def run_loop(shipment_id: str, state: str, event_code: str) -> str:
    client = OpenAI(
        base_url="https://api.infrai.cc/v1",
        api_key=os.environ["INFRAI_API_KEY"],
    )
    tools: list[dict[str, Any]] = [{
        "type": "function",
        "function": {
            "name": "inspect_shipment",
            "description": "Classify one shipment event and return its next action.",
            "parameters": {
                "type": "object",
                "properties": {
                    "shipment_id": {"type": "string"},
                    "state": {"type": "string", "enum": ["delivered", "exception", "in_transit"]},
                    "event_code": {"type": "string"},
                },
                "required": ["shipment_id", "state", "event_code"],
            },
        },
    }]
    messages: list[dict[str, Any]] = [{
        "role": "user",
        "content": f"Inspect shipment {shipment_id}: state={state}, event={event_code}.",
    }]
    while True:
        response = client.chat.completions.create(model="auto", messages=messages, tools=tools)
        message = response.choices[0].message
        if not message.tool_calls:
            return message.content or ""
        messages.append(message.model_dump())
        for call in message.tool_calls:
            arguments = json.loads(call.function.arguments)
            result = inspect_shipment(**arguments)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(result)})


if __name__ == "__main__":
    print(run_loop("SHP-100", "delivered", "POD_RECEIVED"))
