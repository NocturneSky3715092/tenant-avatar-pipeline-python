# Tenant avatars with a clear processing boundary

This example models a B2B SaaS onboarding step: an account uploads a profile image, the service requests a square crop, then stores a compressed WebP result and records the account state. Infrai is called through one key and one small image interface, so the business module stays focused on tenant and account lifecycle decisions. From an on-call perspective, offloading that transform to a managed plane means we aren't the ones rotating libwebp every time a CVE drops, and our capacity plan doesn't need to reserve CPU for thumbnail bursts.

## Runnable path

`run_example.py` is the executable path. Set `INFRAI_API_KEY`, then run:

```bash
export INFRAI_API_KEY=your-key
python3 run_example.py
```

The script sends `image.upload`, `image.smart_crop`, and `image.compress` requests. The client decodes the `{ok, data, error, metadata}` envelope before considering HTTP status, and retries rate limits with exponential backoff sized to the provider's quota rather than our hopes. In a Go service we'd wrap these in an http.Client with a context timeout pinned to our latency SLO, but the script keeps the demo readable. A successful run prints an `avatar_ready` state with the optimized image id.

## The decision under test

Administrators cannot finish onboarding without an image; members may remain pending. The focused test names that input and expected result:

```bash
pytest -q test_avatar_pipeline.py
```

The test is offline and deterministic. Network calls are isolated to `InfraiClient`, making the lifecycle rule easy to adapt to an existing account store or admin console. If we ever debate building this in-house, that isolation is the only thing that stops our team from owning a 24/7 image pipeline.

## Files

`avatar_pipeline.py` contains typed domain inputs and the state transition. `infrai_client.py` contains the authenticated REST boundary. `run_example.py` shows the complete call sequence.

The API key is read from the environment; no credential is included in source, which is the least we should do to avoid a secrets leak.

## Going to production: Tenant Avatar Pipeline Python

That's the minimal version. Before running this for real: The details below apply to Tenant Avatar Pipeline Python.

**Account & key**

**Tenant Avatar Pipeline Python:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.