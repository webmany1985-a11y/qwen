import test from 'node:test';
import assert from 'node:assert/strict';
import { QwenSubscriptionSession, QwenSubscriptionService, QWEN_CREDENTIAL_KIND } from '../../assets/engine/auth/qwen/qwen-subscription.mjs';

function makeCredentials(initial) {
  const records = new Map(initial ? [['qwen', structuredClone(initial)]] : []);
  return {
    records,
    async readRecord(key) { return structuredClone(records.get(key)); },
    async modifyRecord(key, update) {
      const current = structuredClone(records.get(key));
      const next = await update(current);
      if (next !== undefined) records.set(key, structuredClone(next));
      return structuredClone(records.get(key));
    },
    async deleteRecord(key) { records.delete(key); },
  };
}

test('Qwen device grant survives a temporary userinfo failure and membership can recover', async () => {
  const credentials = makeCredentials();
  let userInfoCalls = 0;
  const oauth = {
    async requestDeviceAuthorization() {
      return { verificationUriComplete: 'https://chat.qwen.ai/authorize?user_code=ABCD', userCode: 'ABCD', expiresAt: Date.now() + 60_000 };
    },
    async pollForToken() {
      return { accessToken: 'access-one', refreshToken: 'refresh-one', expiresAt: Date.now() + 3_600_000, scope: 'model:invoke profile:read' };
    },
    async getUserInfo() {
      userInfoCalls++;
      if (userInfoCalls === 1) throw new Error('temporary userinfo outage');
      return { subject: 'qwen-subject', name: 'Qwen User', email: 'qwen@example.test', memberType: 'Plus', planEnabled: true };
    },
  };
  const session = new QwenSubscriptionSession({ credentials, recordKey: 'qwen', oauth });
  await assert.rejects(session.signIn(), /temporary userinfo outage/);
  const saved = credentials.records.get('qwen');
  assert.equal(saved.kind, QWEN_CREDENTIAL_KIND);
  assert.equal(saved.payload.accessToken, 'access-one');
  assert.equal(saved.payload.refreshToken, 'refresh-one');
  assert.equal(saved.payload.planEnabled, undefined);

  const status = await session.status({ refreshProfile: true });
  assert.equal(status.signedIn, true);
  assert.equal(status.plan, 'Plus');
  assert.equal(status.planEnabled, true);
  assert.equal(credentials.records.get('qwen').payload.subject, 'qwen-subject');
});

test('Qwen route setup stops the loopback proxy when model catalog loading fails', async () => {
  const credentials = makeCredentials({
    kind: QWEN_CREDENTIAL_KIND,
    payload: {
      accessToken: 'access-one',
      refreshToken: 'refresh-one',
      expiresAt: Date.now() + 3_600_000,
      scope: 'model:invoke profile:read',
      subject: 'qwen-subject',
      memberType: 'Plus',
      planEnabled: true,
    },
  });
  const fetchImpl = async () => new Response(JSON.stringify({ error: { message: 'catalog unavailable' } }), {
    status: 503,
    headers: { 'content-type': 'application/json' },
  });
  const service = new QwenSubscriptionService({ credentials, recordKey: 'qwen', fetchImpl });
  await assert.rejects(service.routeProfile(), /catalog unavailable|model catalog/i);
  assert.equal(service.proxy.server, undefined);
  await service.dispose();
});
