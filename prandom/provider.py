import json
from pulumi.provider.experimental.provider import DiffRequest, Provider as PuProvider, CreateResponse, DiffResponse, CheckResponse, GetSchemaResponse

from .integer import RandomInteger
from .password import RandomPassword

# Constants
PROVIDER_NAME = "prandom"
VERSION = "0.0.1"

def merge(a: dict, b: dict, path=[]) -> dict:
    for key in b:
        if key in a:
            if isinstance(a[key], dict) and isinstance(b[key], dict):
                merge(a[key], b[key], path + [str(key)])
            elif a[key] != b[key]:
                raise Exception('Conflict at ' + '.'.join(path + [str(key)]))
        else:
            a[key] = b[key]
    return a

class Provider(PuProvider):

    def __init__(self):
        super().__init__()

        # Base structure for the provider schema.
        provider_schema = {
            "name": PROVIDER_NAME,
            "version": VERSION,
            "description": "",
            "displayName": PROVIDER_NAME,
            "config": {},
            "provider": {
                "description": "The provider type for the testprovider package.",
                "type": "object",
                "inputProperties": {},
            },
            "types": {},
            "resources": {},
            "functions": {},
            "language": {},
        }

        # When adding more resource types, merge in their schema here
        provider_schema = merge(RandomInteger.schema, provider_schema)
        provider_schema = merge(RandomPassword.schema, provider_schema)

        self._schema = provider_schema

        # When adding more resource types, register them here
        self._resource_types = {
            RandomInteger.__pulumi_type__ : RandomInteger(),
            RandomPassword.__pulumi_type__: RandomPassword()
        }


    async def get_schema(self, request) -> GetSchemaResponse:
        return GetSchemaResponse(
            schema=json.dumps(self._schema),
        )

    async def check(self, request):
        resource_type = self._resource_types.get(request.type)
        if resource_type is None:
            raise Exception(f"Unknown resource type '{request.type}'")
        return await resource_type.check(request)

    async def read(self, request):
        resource_type = self._resource_types.get(request.type)
        if resource_type is None:
            raise Exception(f"Unknown resource type '{request.type}'")
        return await resource_type.read(request)

    async def diff(self, request: DiffRequest):
        resource_type = self._resource_types.get(request.type)
        if resource_type is None:
            raise Exception(f"Unknown resource type '{request.type}'")
        return await resource_type.diff(request)

    async def create(self, request):
        resource_type = self._resource_types.get(request.type)
        if resource_type is None:
            raise Exception(f"Unknown resource type '{request.type}'")
        return await resource_type.create(request)

    async def update(self, request):
        resource_type = self._resource_types.get(request.type)
        if resource_type is None:
            raise Exception(f"Unknown resource type '{request.type}'")
        return await resource_type.update(request)

    async def delete(self, request):
        resource_type = self._resource_types.get(request.type)
        if resource_type is None:
            raise Exception(f"Unknown resource type '{request.type}'")
        return await resource_type.delete(request)

