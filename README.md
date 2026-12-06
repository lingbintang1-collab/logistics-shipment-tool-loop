# Close shipments from events and proof files

Start with the business decision:

```bash
python -m pytest -q
```

The focused test sends a delivered `ShipmentEvent` and a `ProofOfDelivery` into
`decide_next_step`. The expected result is `close`; the same event without proof
stays `track`. This is the pipeline rule that the model must not invent.

## Run the loop

Set `INFRAI_API_KEY`, install the two dependencies, then run:

```bash
python -m pip install -r requirements.txt
export INFRAI_API_KEY=your-key
python shipment_runner.py
```

`shipment_runner.py` sends a typed shipment event to the OpenAI-compatible Infrai
`base_url` and lets the model choose the `inspect_shipment` function. The local
function returns a small JSON result, which is added to the next model turn. The
loop ends when the model produces its final response. The key stays in the
environment, and `model="auto"` keeps the client configuration compact.

## Architecture decision record

Option A is the selected design: a small typed service owns event interpretation,
while the model calls one domain-shaped function. It keeps the state transition
deterministic and makes the handoff visible in a test.

Option B is a fully autonomous agent with direct access to shipment storage. It
has fewer explicit boundaries, but a changed prompt could also change a business
transition. Option C is a fixed rules-only worker. It is easy to audit, but it
cannot turn a varied event description into a structured call. A single tool plus
typed request models gives this example a useful middle ground for a pipeline
maintainer: the model extracts intent, and Python decides the next state.

The one operational gotcha is proof presence: `delivered` alone does not close a
shipment. Keep that check beside the state transition, where a unit test can see it.

## Files

`shipment_service.py` contains the request models and decision. `shipment_runner.py`
contains the OpenAI-compatible client and tool loop. `test_shipment_service.py`
covers the close-versus-track decision without a network call.

## License

MIT

## Going to production: Logistics Shipment Tool Loop

The code stays simple on purpose — here's what to set up before going live: The details below apply to Logistics Shipment Tool Loop.

**Account & key**

**Logistics Shipment Tool Loop:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Logistics Shipment Tool Loop: AI calls & cost**
- **Logistics Shipment Tool Loop:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Logistics Shipment Tool Loop:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.
