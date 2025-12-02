import random
import string
from pulumi.provider.experimental.property_value import PropertyValue
from pulumi.provider.experimental.provider import (
    Provider as PuProvider,
    CreateRequest, CreateResponse,
    ReadRequest, ReadResponse,
    CheckRequest, CheckResponse,
    DiffRequest, DiffResponse,
    UpdateRequest, UpdateResponse,
    DeleteRequest
)


class RandomPassword(PuProvider):

    """
    Implementation of the `RandomPassword` resource type.
    """

    __pulumi_type__ = "prandom:index:RandomPassword"

    # Schema for this resource type
    schema = {
        "resources": {
            "prandom:index:RandomPassword": {
                "description": "A test resource that generates a random string of a given length and with an optional prefix.",
                "type": "object",
                "properties": {
                    "length": {
                        "type": "integer",
                        "description": "The length of the random string (not including the prefix, if any).",
                    },
                    "result": {
                        "type": "string",
                        "description": "A random string.",
                        "secret": True,
                    },
                },
                "inputProperties": {
                    "length": {
                        "type": "integer",
                        "description": "The length of the random string (not including the prefix, if any).",
                    },
                },
            }
        }
    }

    async def create(self, request: CreateRequest) -> CreateResponse:
        """
        Handle the create request.
        """
        length = request.properties.get("length").value
        prefix = request.properties.get("prefix").value

        result = self._make_random(int(length))
        full_result = f"{prefix}{result}"

        return CreateResponse(
            resource_id=full_result,
            properties={
                "length": PropertyValue(length),
                "result": PropertyValue(full_result),
            },
        )

    async def read(self, request: ReadRequest) -> ReadResponse:
        """
        Handle the read request.
        """
        return ReadResponse(
            resource_id=request.resource_id,
            properties=request.properties,
            inputs=request.inputs,
        )

    async def check(self, request: CheckRequest) -> CheckResponse:
        """
        Handle the check request.
        """
        inputs = request.new_inputs
        if "length" not in inputs:
            raise ValueError("Missing required property 'length'")

        length = inputs.get("length").value
        if not isinstance(length, float):
            raise ValueError(f"Expected 'length' to be a number, got {type(length)}")

        return CheckResponse(inputs=inputs)

    async def diff(self, request: DiffRequest) -> DiffResponse:
        """
        Handle the diff request.
        """
        replaces = []
        if request.old_state.get("length") != request.new_inputs.get("length"):
            replaces.append("length")

        return DiffResponse(
            changes=bool(replaces),
            replaces=replaces,
        )

    async def update(self, request: UpdateRequest) -> UpdateResponse:
        """
        Handle the update request.
        """
        newstate = {}
        if request.olds.get("length") != request.news.get("length"):
            newstate["length"] = request.news.get("length")
        if len(newstate) > 0:
            newstate["result"] = PropertyValue(self._make_random(int(request.news.get("length").value)))
        return UpdateResponse(properties=newstate)

    async def delete(self, request: DeleteRequest) -> None:
        """
        Handle the delete request.

        For a Random resource, Pulumi will remove this from the state but no actual remote
        API needs to be invoked to complete the deletion.
        """
        pass

    @staticmethod
    def _make_random(length: int) -> str:
        """
        Generates a random string of the given length.
        """
        charset = string.ascii_letters + string.digits
        return ''.join(random.choice(charset) for _ in range(length))
