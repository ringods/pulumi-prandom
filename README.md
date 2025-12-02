### pulumi-prandom — Experimental Python Provider with Multiple Resource Types

This repository contains an example Pulumi provider implemented in Python using `pulumi.provider.experimental`. It showcases how to build a true provider process in Python that can host multiple resource types with a single provider, support Pulumi secrets natively, and give you full control over the schema and CRUD lifecycle.

#### What this is
- Experimental provider implementation written in Python using `pulumi.provider.experimental`.
- A real provider (runs as a separate process), not a dynamic provider embedded in your Pulumi program.
- Hosts multiple resource type implementations in one provider package (unlike Python dynamic providers which are typically one‐resource ad hoc implementations).
- First‑class Pulumi secrets support via the provider schema (e.g., `RandomPassword.result` is marked as a secret).
- Because you implement the CRUD methods yourself, you fully control how the resource type schema evolves and how changes are handled in code over time.

#### Files and structure
- `__main__.py`: Entrypoint that starts the provider server process by instantiating the `Provider` and passing it to Pulumi's experimental server.
- `prandom/provider.py`: The `Provider` class implementation. It implements `get_schema` and delegates CRUD calls to the registered resource type classes. It also merges the schemas of each resource type into the provider schema.
- `prandom/integer.py`: Implementation of the `RandomInteger` resource type (`prandom:index:RandomInteger`).
- `prandom/password.py`: Implementation of the `RandomPassword` resource type (`prandom:index:RandomPassword`). The `result` property is marked with `secret: true` in the schema so Pulumi treats it as a Secret automatically.

#### Key capabilities highlighted
- Experimental: relies on `pulumi.provider.experimental` APIs that may change.
- Multiple resource types: you can add more resource classes and have their schemas merged into one provider.
- Secrets: schema can mark outputs as secrets so Pulumi encrypts them in state and redacts them in outputs.
- Schema evolution: you own the CRUD methods (`check`, `diff`, `create`, `read`, `update`, `delete`) and can shape compatibility and migration behavior explicitly.
- True provider process: this provider is built and distributed separately from the Pulumi program that consumes it.

#### Consuming this provider
You can add this provider to a Pulumi project using `pulumi package add` with the Git repository URL:

```
pulumi package add https://github.com/ringods/pulumi-prandom.git
```

Once added, your Pulumi program can reference the resources by their type tokens:

- `prandom:index:RandomPassword`
- `prandom:index:RandomInteger`

Example (Pulumi YAML):

```yaml
name: prandom-consumer
runtime: yaml
resources:
  pwd:
    type: prandom:index:RandomPassword
    properties:
      length: 16

  lucky:
    type: prandom:index:RandomInteger
    properties:
      min: 1
      max: 100

outputs:
  password: ${pwd.result}       # will be treated as a Secret by Pulumi
  number: ${lucky.result}
```

Note: The `pulumi.provider.experimental` surface is evolving. Behavior and import ergonomics may change; the YAML example above is the simplest way to try the provider today.

#### Adding more resource types
To add a new resource type:
- Create a new class in `prandom/` (e.g., `token.py`) extending `pulumi.provider.experimental.provider.Provider`.
- Give it a unique token via `__pulumi_type__` and define its `schema` fragment.
- Implement `check`, `diff`, `create`, `read`, `update`, `delete`.
- Merge its schema and register the type in `prandom/provider.py` (see the existing `RandomInteger` and `RandomPassword` entries).

#### Caveats
- This is experimental; do not rely on it for production without careful testing.
- The provider currently has version `0.0.1` and minimal configuration surface.

#### License
See the repository for licensing details.
