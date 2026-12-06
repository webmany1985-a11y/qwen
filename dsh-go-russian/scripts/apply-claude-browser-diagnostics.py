#!/usr/bin/env python3
"""Add redacted Flutter-side diagnostics for the Claude browser handoff."""
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()

def replace_once(path: Path, old: str, new: str, label: str) -> None:
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one anchor in {path}, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

account = root / "app/lib/state/account_state.dart"
replace_once(
    account,
    "import 'package:dsh_client/dsh_client.dart';\n",
    "import 'package:dsh_client/dsh_client.dart';\nimport 'package:flutter/foundation.dart' show debugPrint;\n",
    "import debugPrint for account browser telemetry",
)
replace_once(
    account,
    """    for (final mode in modes) {
      try {
        if (await launchUrl(url, mode: mode)) return true;
      } catch (_) {
        // No Custom Tabs provider: try the next mode.
      }
    }""",
    """    for (final mode in modes) {
      try {
        debugPrint('[dsh-app auth] account_browser_launch_started mode=${mode.name}');
        final launched = await launchUrl(url, mode: mode);
        debugPrint('[dsh-app auth] account_browser_launch_result mode=${mode.name} launched=$launched');
        if (launched) return true;
      } catch (error) {
        debugPrint('[dsh-app auth] account_browser_launch_error mode=${mode.name} type=${error.runtimeType}');
        // No Custom Tabs provider: try the next mode.
      }
    }""",
    "trace Android account browser launch result",
)

sheet = root / "app/lib/ui/providers/subscription_sheet.dart"
replace_once(
    sheet,
    "import 'package:flutter/material.dart';\n",
    "import 'package:flutter/foundation.dart' show debugPrint;\nimport 'package:flutter/material.dart';\n",
    "import debugPrint for subscription sheet telemetry",
)
replace_once(
    sheet,
    "  bool _browserFailed = false;\n",
    "  bool _browserFailed = false;\n  LoginPhase? _lastLoggedPhase;\n",
    "track last logged login phase",
)
replace_once(
    sheet,
    """    final step = _session!.step;
    if ((step.phase == LoginPhase.open || step.phase == LoginPhase.prompt) && step.url != null && step.url != _opened) {
      unawaited(_open(step.url!));
    }""",
    """    final step = _session!.step;
    if (_lastLoggedPhase != step.phase) {
      _lastLoggedPhase = step.phase;
      debugPrint('[dsh-app auth] subscription_login_step provider=${widget.subscription.name} phase=${step.phase.name} has_url=${step.url != null}');
    }
    if ((step.phase == LoginPhase.open || step.phase == LoginPhase.prompt) && step.url != null && step.url != _opened) {
      debugPrint('[dsh-app auth] subscription_browser_handoff_requested provider=${widget.subscription.name} phase=${step.phase.name}');
      unawaited(_open(step.url!));
    }""",
    "trace Claude subscription step and browser handoff",
)
print("CLAUDE_BROWSER_LAUNCH_DIAGNOSTICS_APPLIED")
