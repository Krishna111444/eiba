# Deployment plan

No public CleanSight 2.0 deployment is approved by this audit. The existing Streamlit demo is a separate research prototype; the custom FastAPI/PWA surface is local in the repository's documented state.

## Low-cost target

Host static PWA assets over HTTPS and the Python API/database on a managed or institution-controlled service after hardening. Keep model training local; measure CPU inference cost before provisioning GPU hosting. Separate experimental data from production data and back up the database with a restoration test. Do not expose the development laptop to the internet.

## Release gates

1. One-jurisdiction, source-reviewed guidance and a usable manual fallback.
2. Remove experimental risk/norm displays from citizen experience; make all claims match `VALIDATION_REGISTER.md`.
3. HTTPS, operator/user identity where needed, restricted CORS, upload body cap at proxy and API, rate limiting, outbound webhook allowlist, secrets management, dependency and licence review, logging without photos, backup/restore test.
4. PWA install and network-loss tests on actual phones; decide whether to bundle ONNX runtime. Keyboard and screen-reader checks.
5. Privacy and ethics sign-off before collecting behavioural or location-linked participant data; explicit founder approval before external publication or public rollout.

Estimated hosting cost and capacity require a measured load profile and chosen provider; no cost figure is asserted yet.
