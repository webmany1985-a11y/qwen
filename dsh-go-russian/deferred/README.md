# Deferred ChatGPT subscription OAuth patches

These patches are preserved as historical work but are not part of the active ordered DSH patch series.

- `chatgpt-subscription-oauth-route-0118.patch`: adds a Pi AI `openai` Sign in with ChatGPT / direct-plan OAuth route.
- `chatgpt-oauth-hardening-tests-0119.patch`: adds tests and scope checks for that same route.

They are deferred because the controlling product goal is the DSH-owned Android client replacement workflow, and the owner-approved project record says not to restart SIWC without materially changed eligibility or service conditions. This OAuth route is distinct from the previously investigated Android-host route. It has not been demonstrated to complete live account login or inference.

The 0118 patch also failed the active patch workflow at line 32 with `patch fragment without header`, blocking all downstream tests. Preserve these files here; do not apply them unless the owner changes route priority and the patch is repaired/rebased with a new validation plan.
