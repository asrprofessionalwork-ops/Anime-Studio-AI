# V20 deployment checklist

## Before deployment
- [ ] Choose an HTTPS domain and hosting account.
- [ ] Deploy the API container and confirm `/api/health` returns `ok: true`.
- [ ] Deploy the frontend at the service root or set the backend HTTPS URL in Settings.
- [ ] Configure a private language-model endpoint and model name.
- [ ] Configure a GPU worker with a tested ComfyUI API workflow.
- [ ] Confirm `/api/capabilities` reports the expected configuration.
- [ ] Generate and play a real AI video clip; configuration status alone is not acceptance.
- [ ] Add authentication, per-user authorization, database persistence and private object storage before accepting real user accounts or private projects.
- [ ] Add durable scene-job queue, worker leases, retries, progress events and restart recovery before long-form production.
- [ ] Set GPU capacity, storage, bandwidth, abuse controls, monitoring, backups and a funding plan.

## Android acceptance test
1. Open the deployed HTTPS URL in Chrome.
2. Install the PWA from the browser menu.
3. Open the installed app.
4. Send a chat message and verify a real model response.
5. Generate a short AI clip and verify it plays and downloads.
6. Close/reopen the app and verify project state is preserved by the deployed persistence layer (not merely browser local storage).

## Current honest status
The supplied V20 ZIP does not include hosted credentials, a provisioned GPU, model weights, production authentication, a durable distributed queue or cloud storage. Those require deployment and operator-owned infrastructure.
