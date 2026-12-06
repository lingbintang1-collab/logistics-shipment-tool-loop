from shipment_service import ProofOfDelivery, ShipmentEvent, decide_next_step


def test_delivered_event_closes_only_with_proof():
    event = ShipmentEvent("SHP-100", "delivered", "POD_RECEIVED")
    proof = ProofOfDelivery("SHP-100", "SHP-100/pod.pdf")

    assert decide_next_step(event, proof).action == "close"
    assert decide_next_step(event, None).action == "track"
