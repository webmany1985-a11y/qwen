# 2026-12-21 — DTO fallback workflow pre-runner failure

- Workflow source changed at commit `04731a2ecd26ff00b0164e212e696f4693540f7e`, targeting `defpackage.mtq0`, `defpackage.ntq0`, and `defpackage.otq0`.
- GitHub check-run `157079640350`, run `50888882396`, job name `fallback`.
- Status completed/failure after approximately 7 seconds. Job metadata reports `steps=null`, `logs_url=null`. JADX fallback did not execute.
- Connector could read check-run metadata but not annotation payload or logs; exact infrastructure reason unknown.
- No rerun was issued. Similar pre-step failures already observed in Run #55 and per-DEX export.
- Response field semantics remain mapped through `nml1.D`/ `nml1.z`; exact JSON descriptor strings remain unproven without `mtq0`.
