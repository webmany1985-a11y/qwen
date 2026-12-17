# ChatGPT Conduit DEX xref diagnostic follow-up

UTC: 2026-12-17T19:08:08Z

## Result from optimized scan
- Evidence workflow commit: `aa7f16ec9b95b2dff8cc5cee6e20e3e31402bbf2`.
- Run `50133534884`, job `154586917866`: SUCCESS; APK assembly/hash check, 11-DEX inventory, Python/Androguard setup, DEX scan, redaction, and artifact upload all passed.
- Artifact `17151804535`, size 606 bytes, SHA-256 `600b9dceae8c6c154bb9134586e6a148b55ccb47831f90c5271834bb7bde17be`; downloaded ZIP integrity checked locally. Embedded APK expected and actual SHA-256 both equal `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX files listed.
- `callers.txt` reported `CALLSITE_COUNT=0` for all 12 target methods (`kow0.M/Q/O/S`, `lau.p/e/j/l/m/k/q`, `vav.b`) and contained no matching method definitions. This is not a valid negative result: the previous source audit confirms these methods exist in JADX exports. The scanner's target-class/method name mapping remains suspect. Cause not yet established.

## Diagnostic change
- Added bounded diagnostics to the helper workflow to list DEX class descriptors containing target class fragments, method definitions whose names match target method names, and invoke instruction output containing target class fragments (maximum 100/200/200 entries respectively).
- Helper workflow commit: `88fc8746ba9ca04e79c54408e6b11468c459b749`; workflow file blob SHA `911f26b11f23165e1efaeea6cfeca6591d673cc4`.
- Diagnostic run `50134273644`, job `154589493532`, run number 7, is in progress. At the last poll, checkout was in progress; DEX analysis had not started.

## Next
Wait for run `50134273644`, download and inspect the artifact, and use the actual descriptors/outputs to fix the matcher. Do not treat zero hits as proof of no callers. Once exact DEX-level callers are established, continue the separate OAuth/DPoP account credential lifecycle investigation. No DSH app source/build/runtime, device/account/settings, or live ChatGPT requests changed.
