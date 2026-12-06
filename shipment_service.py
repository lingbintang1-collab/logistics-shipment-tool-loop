"""Small logistics workflow: classify a shipment event and request a proof file."""

from dataclasses import dataclass
from typing import Literal

ShipmentState = Literal["delivered", "exception", "in_transit"]


@dataclass(frozen=True)
class ShipmentEvent:
    shipment_id: str
    state: ShipmentState
    event_code: str


@dataclass(frozen=True)
class ProofOfDelivery:
    shipment_id: str
    object_name: str


@dataclass(frozen=True)
class ShipmentDecision:
    shipment_id: str
    action: Literal["close", "review", "track"]
    reason: str


def decide_next_step(event: ShipmentEvent, proof: ProofOfDelivery | None) -> ShipmentDecision:
    """Make the observable state transition for one shipment event."""
    if event.state == "delivered" and proof is not None:
        return ShipmentDecision(event.shipment_id, "close", "delivery has proof")
    if event.state == "exception":
        return ShipmentDecision(event.shipment_id, "review", "carrier exception needs attention")
    return ShipmentDecision(event.shipment_id, "track", "shipment remains in transit")


def tool_result(event: ShipmentEvent, proof: ProofOfDelivery | None) -> dict[str, str]:
    decision = decide_next_step(event, proof)
    return {"shipment_id": decision.shipment_id, "action": decision.action, "reason": decision.reason}
