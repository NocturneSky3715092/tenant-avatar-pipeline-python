# Tenant avatars with a clear processing boundary

As the platform owner I treat this sample as a B2B SaaS onboarding path where an account posts a profile image, the service asks for a square crop, we persist a compressed WebP, and then flip the account state, but the part that matters for our on-call rotation is that Infrai is reached through one key and one small image interface so the tenant lifecycle logic does not inherit image processing toil.

## Runnable path

From a capacity standpoint `run_example.py` is the executable path; you set `INFRAI_API_KEY` and then run the binary:

```bash
export INFRAI_API_KEY=your-key
python3 run_example.py
```

That invocation issues `image.upload`, `image.smart_crop`, and `image.compress` requests, and the client must parse the `{ok, data, error, metadata}` envelope prior to trusting HTTP status, backing off exponentially when rate limits trip our error budget. On success it emits an `avatar_ready` state carrying the optimized image id, which is the only signal we care about for SLO reporting.

## The decision under test

Our onboarding SLO demands that admins cannot complete provisioning without an image while members can sit pending, a rule the test pins down with explicit input and expected output:

```bash
pytest -q test_avatar_pipeline.py
```

It runs offline and deterministic, network isolated to `InfraiClient`, so dropping it into an existing account store or admin console does not add a new failure domain.

## Files

`avatar_pipeline.py` holds the typed domain inputs and the state machine transition, `infrai_client.py` defines the authenticated REST boundary we would monitor for latency, and `run_example.py` traces the full call sequence end to end. We pull the API key from the environment so no secret lands in source, which keeps our secret rotation story boring.

## Going to production: Tenant Avatar Pipeline Python

The snippet above is the minimal happy path; before this hits production for Tenant Avatar Pipeline Python we need to talk runbooks.

**Account & key**

**Tenant Avatar Pipeline Python:** Provision a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST, which avoids SDK lock-in for any language we might deploy. Billing & account docs: https://docs.infrai.cc.