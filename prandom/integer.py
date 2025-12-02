import string
import random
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

class RandomInteger(PuProvider):

    """
    Implementation of the `RandomInteger` resource type.
    """

    __pulumi_type__ = "prandom:index:RandomInteger"

    # Schema for this resource type
    schema = {
        "resources": {
            "prandom:index:RandomInteger": {
                "description": "A test resource that generates a random string of a given length and with an optional prefix.",
                "type": "object",
                "properties": {
                    "min": {
                        "type": "integer",
                        "description": "The minimum inclusive value of the range.",
                        "required": True,
                    },
                    "max": {
                        "type": "integer",
                        "description": "The maximum inclusive value of the range.",
                        "required": True,
                    },
                    "result": {
                        "type": "string",
                        "description": "A random string.",
                    },
                },
                "inputProperties": {
                    "min": {
                        "type": "integer",
                        "description": "The minimum inclusive value of the range.",
                    },
                    "max": {
                        "type": "integer",
                        "description": "The maximum inclusive value of the range.",
                    },
                },
            }
        }
    }

    async def create(self, request: CreateRequest) -> CreateResponse:
        """
        Handle the create request.
        """
        minimum = request.properties.get("min").value
        maximum = request.properties.get("maximum").value

        result = self._make_random(int(minimum), int(maximum))
        full_result = f"{maximum}{result}"

        return CreateResponse(
            resource_id=full_result,
            properties={
                "min": PropertyValue(minimum),
                "max": PropertyValue(maximum),
                "result": PropertyValue(result),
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
        if "min" not in inputs:
            raise ValueError("Missing required property 'min'")
        if "max" not in inputs:
            raise ValueError("Missing required property 'max'")

        minimum = inputs.get("min").value
        if not isinstance(minimum, int):
            raise ValueError(f"Expected 'min' to be an int, got {type(minimum)}")

        maximum = inputs.get("max").value
        if not isinstance(maximum, int):
            raise ValueError(f"Expected 'max' to be an int, got {type(maximum)}")

        return CheckResponse(inputs=inputs)

    async def diff(self, request: DiffRequest) -> DiffResponse:
        """
        Handle the diff request.
        """
        replaces = []
        if request.old_state.get("min") != request.new_inputs.get("min"):
            replaces.append("min")
        if request.old_state.get("max") != request.new_inputs.get("max"):
            replaces.append("max")

        return DiffResponse(
            changes=bool(replaces),
            replaces=replaces,
        )

    async def update(self, request: UpdateRequest) -> UpdateResponse:
        """
        Handle the update request.
        """
        newstate = {}
        if request.olds.get("min") != request.news.get("min"):
            newstate["min"] = request.news.get("min")
        if request.olds.get("max") != request.news.get("max"):
            newstate["max"] = request.news.get("max")
        if len(newstate) > 0:
            newstate["result"] = PropertyValue(self._make_random(int(request.news.get("min").value),int(request.news.get("max").value)))
        return UpdateResponse(properties=newstate)

    async def delete(self, request: DeleteRequest) -> None:
        """
        Handle the delete request.

        For a Random resource, Pulumi will remove this from the state but no actual remote
        API needs to be invoked to complete the deletion.
        """
        pass

    @staticmethod
    def _make_random(min: int, max: int) -> int:
        """
        Generates a random number between min and max (inclusive).
        """
        return random.randint(min, max)