#!/usr/bin/env python3
from __future__ import annotations
import hashlib, json, os, shutil, tarfile, tempfile
from pathlib import Path
ARCHIVE_SHA256="c9be136baf0972bb6fc32299b3c192e8b1d203585adf90715b749d220b1355bd"
ARCHIVE_NAME="qwen-subscription-prototype-20261211.tar.gz"
QWEN="qwen-subscription"
def once(text,old,new,label):
 n=text.count(old)
 if n!=1: raise RuntimeError(f"{label}: expected one anchor, found {n}")
 return text.replace(old,new,1)
def patch(path,marker,ops):
 if not path.is_file(): raise RuntimeError(f"missing source: {path}")
 text=path.read_text(encoding="utf-8")
 if marker in text:return
 for old,new,label in ops:text=once(text,old,new,label)
 path.write_text(text,encoding="utf-8")
def arb(path,key,value):
 text=path.read_text(encoding="utf-8")
 if f'"{key}"' in text:return
 body=text.rstrip()
 if not body.endswith("}"):raise RuntimeError(f"invalid ARB: {path}")
 body=body[:-1].rstrip()
 if not body.endswith("{"):body+=","
 body+=f'\n  {json.dumps(key,ensure_ascii=False)}: {json.dumps(value,ensure_ascii=False)}\n}}\n'
 json.loads(body);path.write_text(body,encoding="utf-8")
def bridge(root):
 p=root/"app/assets/engine/auth/bridge.mjs"
 ops=[
("  anthropic: Object.freeze({\n    displayName: 'Claude',\n    // pi-ai's Claude login prefers 53692 and falls back to any free port (the\n    // redirect URI names the port it got), so a callback is always possible.\n    callbackPort: undefined,\n  }),\n})",
 "  anthropic: Object.freeze({\n    displayName: 'Claude',\n    // pi-ai's Claude login prefers 53692 and falls back to any free port (the\n    // redirect URI names the port it got), so a callback is always possible.\n    callbackPort: undefined,\n  }),\n  'qwen-subscription': Object.freeze({ displayName: 'Qwen', qwen: true }),\n})\nconst QWEN_PROVIDER = 'qwen-subscription'","provider registry"),
("  #siwc\n  #usageFlight = new Map()","  #siwc\n  #qwen\n  #usageFlight = new Map()","qwen field"),
("    siwc = () => undefined,\n","    siwc = () => undefined,\n    qwen = () => undefined,\n","qwen constructor argument"),
("    this.#siwc = siwc\n","    this.#siwc = siwc\n    this.#qwen = qwen\n","qwen assignment"),
("    for (const id of Object.keys(PROVIDERS)) {\n      let record",
"""    for (const id of Object.keys(PROVIDERS)) {
      if (id === QWEN_PROVIDER) {
        const qwen = this.#qwen()
        if (!qwen) continue
        let status = { signedIn: false }
        if (qwen) {
          try { status = await qwen.status({ refreshProfile: true }) }
          catch (error) {
            this.#log('qwen-subscription: account refresh failed; using saved status: ' + describeFailure(error))
            try { status = await qwen.status({ refreshProfile: false }) } catch {}
          }
        }
        const entry = { id, signedIn: status?.signedIn === true }
        if (status?.account) entry.account = status.account
        if (status?.plan) entry.plan = status.plan
        if (typeof status?.planEnabled === 'boolean') entry.planEnabled = status.planEnabled
        if (entry.signedIn && entry.planEnabled === true) {
          try { await this.#serialized(() => this.#ensureQwenRoute()); entry.routeAvailable = true }
          catch (error) {
            this.#log('qwen-subscription: route unavailable: ' + describeFailure(error))
            try { await this.#serialized(() => this.#removeQwenRoute()) }
            catch (cleanupError) { this.#log('qwen-subscription: route cleanup failed: ' + describeFailure(cleanupError)) }
            entry.routeAvailable = false
          }
        } else {
          try { await this.#serialized(() => this.#removeQwenRoute()) }
          catch (error) { this.#log('qwen-subscription: route cleanup failed: ' + describeFailure(error)) }
        }
        providers.push(entry)
        continue
      }
      let record""","qwen list branch"),
("    if (spec.siwc) return { provider, status: 'unsupported', windows: [] }","    if (spec.siwc || spec.qwen) return { provider, status: 'unsupported', windows: [] }","qwen usage"),
("    if (newAccount === true && !spec.siwc) {","    if (newAccount === true && !spec.siwc && !spec.qwen) {","qwen new account"),
("    if (spec.siwc) return this.#runSiwc(attempt, spec.siwc, newAccount)","    if (spec.siwc) return this.#runSiwc(attempt, spec.siwc, newAccount)\n    if (spec.qwen) return this.#runQwen(attempt, this.#qwen())","qwen run dispatch"),
("    try {\n      await this.#serialized(async () => {\n        // Route first: a grant without a route is repaired by list(); a route",
"""    if (spec.qwen) {
      const qwen = this.#qwen()
      if (!qwen) throw new this.#RemoteError('app-auth/qwen-unavailable', 'Qwen account sign-in is unavailable.', {})
      try { await this.#serialized(() => this.#removeQwenRoute()) }
      catch (error) { this.#log('qwen-subscription: route removal before sign-out failed: ' + describeFailure(error)) }
      const result = await qwen.signOut()
      if (result?.revocationUnconfirmed) throw new this.#RemoteError('app-auth/revocation-unconfirmed', 'You are signed out on this device, but Qwen could not confirm remote token revocation.', {})
      this.#log('qwen-subscription: signed out')
      return {}
    }
    try {
      await this.#serialized(async () => {
        // Route first: a grant without a route is repaired by list(); a route""","qwen sign-out"),
("  async #runSiwc(attempt, siwc, newAccount) {",
"""  async #runQwen(attempt, qwen) {
    if (!qwen) { this.#finish(attempt, 'failed', 'Qwen account sign-in is unavailable.'); return }
    try {
      const status = await qwen.signIn({
        signal: attempt.controller.signal,
        onDevice: (device) => this.#onNotice(attempt, { url: device.url, code: device.code }),
      })
      if (status?.signedIn && status.planEnabled === true) {
        try { await this.#serialized(() => this.#ensureQwenRoute()) }
        catch (error) {
          this.#log('qwen-subscription: signed in but route setup failed: ' + describeFailure(error))
          try { await this.#serialized(() => this.#removeQwenRoute()) }
          catch (cleanupError) { this.#log('qwen-subscription: route cleanup failed: ' + describeFailure(cleanupError)) }
        }
      } else {
        try { await this.#serialized(() => this.#removeQwenRoute()) }
        catch (error) { this.#log('qwen-subscription: route cleanup failed: ' + describeFailure(error)) }
      }
      this.#finish(attempt, 'done')
    } catch (error) {
      if (attempt.controller.signal.aborted || attempt.timedOut || attempt.cancelRequested) this.#finishWithdrawn(attempt)
      else { this.#log('qwen-subscription: sign-in failed'); this.#finish(attempt, 'failed', describeFailure(error)) }
    }
  }

  async #runSiwc(attempt, siwc, newAccount) {""","qwen runner"),
("  /** Declares \x60providers.<id>\x60 (catalog route: only a display name) unless some route already exists. */\n  async #ensureRoute(provider) {",
"""  async #ensureQwenRoute() {
    const qwen = this.#qwen()
    if (!qwen) throw new this.#RemoteError('app-auth/qwen-unavailable', 'Qwen account provider is unavailable.', {})
    const profile = await qwen.routeProfile()
    if (profile?.api !== 'openai-completions' || !profile.baseUrl?.startsWith('http://127.0.0.1:') ||
        profile.headers?.['X-DSH-Subscription'] !== 'qwen' || !profile.headers?.Authorization?.startsWith('Bearer ')) {
      throw new this.#RemoteError('app-auth/qwen-route-invalid', 'Qwen returned an invalid local provider route.', {})
    }
    const { settings, section } = this.#section()
    const effective = section.value?.providers?.[QWEN_PROVIDER]
    const own = section.user?.providers?.[QWEN_PROVIDER]
    if (isObject(effective) && own?.headers?.['X-DSH-Subscription'] !== 'qwen') {
      throw new this.#RemoteError('app-auth/provider-conflict', 'A user-defined Qwen provider already exists; refusing to overwrite it.', {})
    }
    const value = { ...(isObject(own) ? own : {}), ...profile }
    await settings.mutate(this.#settingsNs, [{ op: 'set', path: ['providers', QWEN_PROVIDER], value }])
    this.#log('qwen-subscription: loopback provider route declared')
    return true
  }

  async #removeQwenRoute() {
    const { settings, section } = this.#section()
    const own = section.user?.providers?.[QWEN_PROVIDER]
    if (!isObject(own) || own.headers?.['X-DSH-Subscription'] !== 'qwen') return 'not-owned'
    await settings.mutate(this.#settingsNs, [{ op: 'unset', path: ['providers', QWEN_PROVIDER] }])
    this.#log('qwen-subscription: loopback provider route removed')
    return 'removed'
  }

  /** Declares \x60providers.<id>\x60 (catalog route: only a display name) unless some route already exists. */
  async #ensureRoute(provider) {""","qwen route helpers"),
]
 patch(p,"async #ensureQwenRoute()",ops)
def index(root):
 p=root/"app/assets/engine/auth/index.mjs"
 patch(p,"qwen: () => this.#qwen",[
 ("import { AuthBridge } from './bridge.mjs'","import { AuthBridge, recordKeyFor } from './bridge.mjs'\nimport { QwenSubscriptionService } from './qwen/qwen-subscription.mjs'","imports"),
 ("  #siwc\n","  #siwc\n  #qwen\n","plugin field"),
 ("    this.bridge = new AuthBridge({ get: (name) => ctx.get(name), RemoteError, siwc: () => this.#siwc })\n    ctx.effect(() => () => this.bridge.dispose(), 'appAuth: sign-in attempts')",
  "    this.#qwen = new QwenSubscriptionService({ credentials: ctx.get('credentials'), recordKey: recordKeyFor('qwen-subscription') })\n    this.bridge = new AuthBridge({ get: (name) => ctx.get(name), RemoteError, siwc: () => this.#siwc, qwen: () => this.#qwen })\n    ctx.effect(() => () => this.bridge.dispose(), 'appAuth: sign-in attempts')\n    ctx.effect(() => () => this.#qwen?.dispose(), 'appAuth: Qwen Account Subscription')","appAuth wiring"),
 ])
def smoke(root):
 p=root/"app/tool/engine_auth/smoke-real-dsh.mjs"
 patch(p,"Qwen module and provider are included in real-DSH smoke overlay",[
 ("for (const name of ['index.mjs', 'bridge.mjs']) copyFileSync(join(BRIDGE, name), join(guest, name))",
  "for (const name of ['index.mjs', 'bridge.mjs']) copyFileSync(join(BRIDGE, name), join(guest, name))\n// Qwen module and provider are included in real-DSH smoke overlay.\nconst qwenGuest = join(guest, 'qwen')\nmkdirSync(qwenGuest, { recursive: true })\ncopyFileSync(join(BRIDGE, 'qwen', 'qwen-subscription.mjs'), join(qwenGuest, 'qwen-subscription.mjs'))",
  "copy Qwen module required by static index import"),
 ("JSON.stringify({ providers: [{ id: 'openai-codex', signedIn: false }, { id: 'anthropic', signedIn: false }] })",
  "JSON.stringify({ providers: [{ id: 'openai-codex', signedIn: false }, { id: 'anthropic', signedIn: false }, { id: 'qwen-subscription', signedIn: false }] })",
  "expect Qwen subscription provider on fresh home"),
 ("  console.log('== appAuth/list on a fresh home')\n  const fresh = await value('appAuth/list')",
  "  console.log(`== appAuth/list on a fresh home`)\n  check(existsSync(join(guest, 'qwen', 'qwen-subscription.mjs')), 'Qwen adapter module mounted for static import')\n  const fresh = await value('appAuth/list')",
  "  console.log('== appAuth/list on a fresh home')\n  check(existsSync(join(guest, 'qwen', 'qwen-subscription.mjs')), 'Qwen adapter module mounted for static import')\n  const fresh = await value('appAuth/list')","assert Qwen module mounted"),
 ])
def dart(root):
 api=root/"packages/dsh_client/lib/src/subscriptions_api.dart"
 patch(api,"qwen('qwen-subscription')",[
 ("  chatgptOfficial('openai-siwc');","  chatgptOfficial('openai-siwc'),\n  qwen('qwen-subscription');","enum"),
 ("    this.account,\n    this.planEnabled,","    this.account,\n    this.plan,\n    this.planEnabled,","plan ctor"),
 ("  final String? account;\n\n  /// Whether the official ChatGPT grant permits subscription inference.\n  /// Omitted for older bridges and legacy subscriptions.\n  final bool? planEnabled;","  final String? account;\n\n  /// Account plan label reported by the provider, when available.\n  final String? plan;\n\n  /// Whether the account plan permits subscription inference.\n  /// Omitted for older bridges and legacy subscriptions.\n  final bool? planEnabled;","plan field"),
 ("    account: asString(json['account']),\n    planEnabled: switch (json['planEnabled']) {\n      final bool value => value,\n      _ => null,\n    },","    account: asString(json['account']),\n    plan: asString(json['plan']),\n    planEnabled: switch (json['planEnabled']) {\n      final bool value => value,\n      _ => null,\n    },","plan json"),
 ])
 patch(root/"app/lib/state/subscriptions_state.dart","Subscription.qwen => 'Qwen'",[
 ("  Subscription.claude => 'Claude',","  Subscription.claude => 'Claude',\n  Subscription.qwen => 'Qwen',","label")])
 patch(root/"app/lib/ui/providers/subscription_sheet.dart","Subscription.qwen => 'Q'",[
 ("  Subscription.claude => 'C',","  Subscription.claude => 'C',\n  Subscription.qwen => 'Q',","monogram")])
 page=root/"app/lib/ui/providers/subscription_page.dart"
 patch(page,"l10n.engineQwenPlanNotEnabled",[
 ("  bool get _official => widget.subscription == Subscription.chatgptOfficial;","  bool get _official => widget.subscription == Subscription.chatgptOfficial;\n  bool get _qwen => widget.subscription == Subscription.qwen;","qwen flag"),
 ("if (_official && error is DshRemoteException && error.code == 'app-auth/revocation-unconfirmed')","if ((_official || _qwen) && error is DshRemoteException && error.code == 'app-auth/revocation-unconfirmed')","revocation feedback"),
 ("                ),\n              ],\n            ),\n            gap,\n            if (signOutPending)","                ),\n                if (_qwen && status?.plan?.trim().isNotEmpty == true)\n                  ListPageRow(icon: AppIcons.account, title: l10n.engineQwenPlanTitle, value: status!.plan!),\n              ],\n            ),\n            gap,\n            if (signOutPending)","plan row"),
 ("            else if (_official && signedIn && status?.planEnabled == false)\n              FeatureMessage(\n                icon: AppIcons.account,\n                title: l10n.engineSubscriptionPlanNotEnabled,\n                action: _busy\n                    ? null\n                    : (l10n.chatSignInAgain, () => showSubscriptionLogin(context, widget.subscription)),\n              )",
  "            else if (_official && signedIn && status?.planEnabled == false)\n              FeatureMessage(\n                icon: AppIcons.account,\n                title: l10n.engineSubscriptionPlanNotEnabled,\n                action: _busy\n                    ? null\n                    : (l10n.chatSignInAgain, () => showSubscriptionLogin(context, widget.subscription)),\n              )\n            else if (_qwen && signedIn && status?.planEnabled == false)\n              FeatureMessage(\n                icon: AppIcons.account,\n                title: l10n.engineQwenPlanNotEnabled,\n                action: _busy\n                    ? null\n                    : (l10n.chatSignInAgain, () => showSubscriptionLogin(context, widget.subscription)),\n              )","plan gate"),
 ])
def main():
 repo=Path(__file__).resolve().parents[1];script_dir=Path(__file__).resolve().parent
 archive=Path(os.environ.get("QWEN_SUBSCRIPTION_ARCHIVE",str(repo/"inbox"/ARCHIVE_NAME))).resolve()
 if not archive.is_file():raise RuntimeError(f"missing Qwen archive: {archive}")
 digest=hashlib.sha256(archive.read_bytes()).hexdigest()
 if digest!=ARCHIVE_SHA256:raise RuntimeError(f"Qwen archive SHA mismatch: {digest}")
 root=Path(os.environ.get("DSH_UPSTREAM_ROOT","upstream")).resolve()
 if not root.is_dir():raise RuntimeError(f"missing upstream source: {root}")
 with tempfile.TemporaryDirectory(prefix="dsh-qwen-") as tmp:
  extracted=Path(tmp)
  with tarfile.open(archive,"r:gz") as bundle:
   for name in ("qwen-subscription.mjs","qwen-subscription.test.mjs","README.md"):
    source=bundle.extractfile(name)
    if source is None:raise RuntimeError(f"missing archive member: {name}")
    (extracted/name).write_bytes(source.read())
  module=(extracted/"qwen-subscription.mjs").read_text(encoding="utf-8")
  module=once(module,"    if (status.planEnabled) await this.proxy.routeProfile();\n    else await this.proxy.stop();\n    return status;","    if (!status.planEnabled) await this.proxy.stop();\n    return status;","defer proxy startup to route registration")
  module=once(module,
"""    const tokens = await this.oauth.pollForToken(device, { signal });
    const user = await this.oauth.getUserInfo(tokens.accessToken, signal);
    const payload = {
      accessToken: tokens.accessToken,
      refreshToken: tokens.refreshToken,
      expiresAt: tokens.expiresAt,
      scope: tokens.scope,
      subject: user.subject,
      name: user.name,
      email: user.email,
      memberType: user.memberType,
      planEnabled: user.planEnabled,
      models: undefined,
      modelsUpdatedAt: undefined,
    };
    await this.#write(payload);
    return this.statusFrom(user);""",
"""    const tokens = await this.oauth.pollForToken(device, { signal });
    const payload = {
      accessToken: tokens.accessToken,
      refreshToken: tokens.refreshToken,
      expiresAt: tokens.expiresAt,
      scope: tokens.scope,
      models: undefined,
      modelsUpdatedAt: undefined,
    };
    // Persist the completed OAuth grant before membership lookup. A temporary
    // userinfo failure must not discard a valid device-code authorization.
    await this.#write(payload);
    const user = await this.oauth.getUserInfo(tokens.accessToken, signal);
    await this.credentials.modifyRecord(this.recordKey, (current) => {
      if (current?.kind !== QWEN_CREDENTIAL_KIND || current.payload?.accessToken !== tokens.accessToken) return current;
      return { kind: QWEN_CREDENTIAL_KIND, payload: { ...current.payload, subject: user.subject, name: user.name, email: user.email, memberType: user.memberType, planEnabled: user.planEnabled } };
    });
    return this.statusFrom(user);""",
"persist OAuth grant before membership lookup")
  module=once(module,
"""      if (current?.kind !== QWEN_CREDENTIAL_KIND || current.payload?.subject !== user.subject) return current;""",
"""      if (current?.kind !== QWEN_CREDENTIAL_KIND || current.payload?.accessToken !== token) return current;""",
"guard membership update by current access token")
  module=once(module,
"return { kind: QWEN_CREDENTIAL_KIND, payload: { ...current.payload, name: user.name, email: user.email, memberType: user.memberType, planEnabled: user.planEnabled } };",
"return { kind: QWEN_CREDENTIAL_KIND, payload: { ...current.payload, subject: user.subject, name: user.name, email: user.email, memberType: user.memberType, planEnabled: user.planEnabled } };",
"persist recovered Qwen subject")
  module=once(module,
"""    return this.proxy.routeProfile();
  }

  async signOut(signal) {""",
"""    try {
      return await this.proxy.routeProfile();
    } catch (error) {
      await this.proxy.stop().catch(() => undefined);
      throw error;
    }
  }

  async signOut(signal) {""",
"stop proxy when route setup fails")
  auth=root/"app/assets/engine/auth/qwen";auth.mkdir(parents=True,exist_ok=True)
  (auth/"qwen-subscription.mjs").write_text(module,encoding="utf-8")
 node=root/"app/tool/engine_auth";node.mkdir(parents=True,exist_ok=True)
 shutil.copy2(script_dir/"qwen-subscription-bridge.test.mjs",node/"qwen-subscription-bridge.test.mjs")
 shutil.copy2(script_dir/"qwen-subscription-hardening.test.mjs",node/"qwen-subscription-hardening.test.mjs")
 dartdir=root/"app/test/providers";dartdir.mkdir(parents=True,exist_ok=True)
 shutil.copy2(script_dir/"qwen_subscription_test.dart",dartdir/"qwen_subscription_test.dart")
 bridge(root);index(root);dart(root);smoke(root)
 arb(root/"app/lib/l10n/parts/engine_en.arb","engineQwenPlanTitle","Account plan")
 arb(root/"app/lib/l10n/parts/engine_en.arb","engineQwenPlanNotEnabled","A Qwen Plus or Pro subscription is required for this account route.")
 arb(root/"app/lib/l10n/parts/engine_zh.arb","engineQwenPlanTitle","账户套餐")
 arb(root/"app/lib/l10n/parts/engine_zh.arb","engineQwenPlanNotEnabled","此账户路线需要 Qwen Plus 或 Pro 订阅。")
 arb(root/"app/lib/l10n/parts/engine_ru.arb","engineQwenPlanTitle","Тариф аккаунта")
 arb(root/"app/lib/l10n/parts/engine_ru.arb","engineQwenPlanNotEnabled","Для этого маршрута нужна подписка Qwen Plus или Pro.")
 print("Qwen Account Plus/Pro integration applied (source-only test run).")
if __name__=="__main__":main()
