# Sprint 0 — Metricool discovery

Date: 2026-12-09
Source: Connected Metricool `getBrandSettings` response.

## Observed brand inventory

One brand was returned by the connected account:

| Field | Observed value |
|---|---|
| Brand label | `fotografialbert` |
| Brand ID | `7078994` |
| Timezone | `Europe/Madrid` |
| Network data present | TikTok: `albrt183`; YouTube channel ID: `UCZtCIklRSUGMD2tGz7iv1nA` |
| Shared brand | No |

## Interpretation and limits

- This is the inventory returned by the current Metricool connection, not proof that the user has no other social accounts or brands outside Metricool.
- The response exposes TikTok and YouTube identifiers. It does not provide enough detail to confirm the full set of connected publishing channels, permissions, analytics scopes, plan entitlements, or existing editorial workflows.
- Do not infer an Instagram publishing connection solely from the brand label or profile image.
- No posts were created, edited, scheduled, or published. No account settings were changed.

## Follow-up discovery

1. Inspect Metricool's connected channels and brand settings in more detail, including plan/API permissions and existing workflow conventions.
2. Confirm whether MIDMarkets and any additional brands are managed in Metricool or elsewhere.
3. Identify the AI CORE source workspace/repository and runtime before designing integration points.
4. Review the supplied Zernio API v2 migration guide before finalizing a provider adapter.
