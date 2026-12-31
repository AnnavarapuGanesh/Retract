from uuid import uuid4

from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentExtension,
    AgentInterface,
    AgentSkill,
    SendMessageRequest,
    SendMessageResponse,
)
from google.protobuf.json_format import MessageToDict, ParseDict

EXT = "urn:retract:recall:v1"
HEADERS = {"A2A-Extensions": EXT, "A2A-Version": "1.0"}


def card(org):
    return MessageToDict(
        AgentCard(
            name=org,
            description="Synthetic recall coordinator",
            version="0.1.0",
            supported_interfaces=[
                AgentInterface(
                    url=f"http://{org}:8000",
                    protocol_binding="HTTP+JSON",
                    protocol_version="1.0",
                )
            ],
            capabilities=AgentCapabilities(
                extensions=[AgentExtension(uri=EXT, required=True)]
            ),
            default_input_modes=["application/json"],
            default_output_modes=["application/json"],
            skills=[
                AgentSkill(
                    id="recall",
                    name="Recall",
                    description="Verify signed notices",
                    tags=["retract"],
                )
            ],
        )
    )


def pack(record, reply=False):
    kind = SendMessageResponse if reply else SendMessageRequest
    message = {
        "messageId": str(uuid4()),
        "role": "ROLE_AGENT" if reply else "ROLE_USER",
        "extensions": [EXT],
        "parts": [{"data": {"signed": record.model_dump_json()}}],
    }
    return MessageToDict(ParseDict({"message": message}, kind()))


def unpack(data, model, reply=False):
    wire = ParseDict(data, SendMessageResponse() if reply else SendMessageRequest())
    msg = MessageToDict(wire.message)
    if msg["role"] != ("ROLE_AGENT" if reply else "ROLE_USER") or msg["extensions"] != [
        EXT
    ]:
        raise ValueError("unexpected message")
    (part,) = msg["parts"]
    return model.model_validate_json(part["data"]["signed"])
