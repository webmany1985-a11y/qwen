import 'dart:convert';

/// OpenAI-compatible wire helpers for the visible Qwen Chat WebView bridge.
///
/// This is deliberately a UI bridge, not a private Qwen web API client. The
/// browser session and its cookies stay inside Android WebView.
class QwenChatWebProtocol {
  QwenChatWebProtocol._();

  static const modelId = 'qwen-chat-web-current';
  static const modelName = 'Qwen Chat Web (current UI selection)';

  static Map<String, Object?> modelsResponse() => {
        'object': 'list',
        'data': [
          {
            'id': modelId,
            'object': 'model',
            'created': 0,
            'owned_by': 'qwen-chat-web',
          },
        ],
      };

  static bool authorized(String? header, String key) =>
      key.isNotEmpty && header == 'Bearer $key';

  /// Replays the complete DSH history into a fresh visible Qwen Chat thread.
  /// Only text content is accepted; image/audio/video parts are rejected
  /// instead of silently discarded.
  static String normalizeMessages(Object? raw) {
    if (raw is! List) {
      throw const FormatException('messages must be an array');
    }
    final lines = <String>[
      'SYSTEM:\nThis text bridge cannot invoke external DSH function tools or return function calls. Answer directly in text.',
    ];
    var hasUser = false;
    for (final item in raw) {
      if (item is! Map) {
        throw const FormatException('each message must be an object');
      }
      final role = item['role']?.toString() ?? '';
      if (role != 'system' &&
          role != 'developer' &&
          role != 'user' &&
          role != 'assistant' &&
          role != 'tool') {
        throw FormatException('unsupported message role: $role');
      }
      final text = _textContent(item['content']);
      if (role == 'user') hasUser = true;
      final label = role == 'tool' ? 'TOOL RESULT' : role.toUpperCase();
      lines.add(label + ':\n' + text);
    }
    if (!hasUser) {
      throw const FormatException('at least one user message is required');
    }
    return lines.join('\n\n');
  }

  static String _textContent(Object? value) {
    if (value == null) return '';
    if (value is String) return value;
    if (value is List) {
      final parts = <String>[];
      for (final part in value) {
        if (part is Map &&
            part['type'] == 'text' &&
            part['text'] is String) {
          parts.add(part['text'] as String);
        } else {
          throw const FormatException(
            'Qwen Chat Web bridge currently supports text-only messages',
          );
        }
      }
      return parts.join();
    }
    throw const FormatException(
      'Qwen Chat Web bridge currently supports text-only messages',
    );
  }

  static Map<String, Object?> chunk({
    required String id,
    required String model,
    required Map<String, Object?> delta,
    String? finishReason,
  }) =>
      {
        'id': id,
        'object': 'chat.completion.chunk',
        'created': DateTime.now().millisecondsSinceEpoch ~/ 1000,
        'model': model,
        'choices': [
          {
            'index': 0,
            'delta': delta,
            'finish_reason': finishReason,
          },
        ],
      };

  static Map<String, Object?> completion({
    required String id,
    required String model,
    required String text,
  }) =>
      {
        'id': id,
        'object': 'chat.completion',
        'created': DateTime.now().millisecondsSinceEpoch ~/ 1000,
        'model': model,
        'choices': [
          {
            'index': 0,
            'message': {'role': 'assistant', 'content': text},
            'finish_reason': 'stop',
          },
        ],
      };

  static String sseFrame(Object? data) => 'data: ' + jsonEncode(data) + '\n\n';

  /// A small status probe. It reads visible DOM state only; it never reads
  /// browser-held session material or network responses.
  static const statusScript = r'''(() => {
    const body = (document.body?.innerText || '').toLowerCase();
    const composer = document.querySelector('textarea.message-input-textarea, textarea, [contenteditable="true"]');
    const challengeNodes = Array.from(document.querySelectorAll(
      '[role="alert"], [class*="captcha"], [id*="captcha"], iframe[src*="captcha"], [class*="challenge"], [class*="verify"]'
    ));
    const challengeText = challengeNodes.map((el) => el.innerText || el.textContent || '').join(' ').toLowerCase();
    const challenge = /captcha|verify|unusual activity|access denied|机器人|安全检查|滑块/.test(challengeText) ||
      (!composer && /captcha|verify your browser|unusual activity|access denied|机器人|安全检查|滑块/.test(body));
    if (challenge) return 'challenge';
    const loginButton = Array.from(document.querySelectorAll('button,a,[role="button"]'))
      .some((el) => {
        const rect = el.getBoundingClientRect();
        const label = [el.innerText || '', el.getAttribute('aria-label') || '', el.getAttribute('title') || ''].join(' ').toLowerCase();
        return rect.width > 0 && rect.height > 0 && /sign in|log in|登录|注册/.test(label);
      });
    return composer && !loginButton ? 'ready' : 'login';
  })()''';

  /// Drives the ordinary visible Qwen Chat UI. It deliberately stops on
  /// login/challenge/selector failures and never calls private web endpoints.
  static String buildAutomationScript({
    required String id,
    required String prompt,
  }) {
    final encodedId = jsonEncode(id);
    final encodedPrompt = jsonEncode(prompt);
    return r'''(async function() {
      const id = ''' +
        encodedId +
        r''';
      const prompt = ''' +
        encodedPrompt +
        r''';
      const post = (event) => {
        try { window.DshQwen.postMessage(JSON.stringify(Object.assign({id: id}, event))); }
        catch (_) {}
      };
      const visible = (el) => {
        if (!el) return false;
        const rect = el.getBoundingClientRect();
        const style = window.getComputedStyle(el);
        return rect.width > 0 && rect.height > 0 &&
          style.display !== 'none' && style.visibility !== 'hidden';
      };
      const labels = (el) => [
        el?.innerText || '',
        el?.getAttribute?.('aria-label') || '',
        el?.getAttribute?.('title') || '',
        String(el?.className || '')
      ].join(' ').toLowerCase();
      const challengeText = () => {
        const body = (document.body?.innerText || '').toLowerCase();
        const nodes = Array.from(document.querySelectorAll(
          '[role="alert"], [class*="captcha"], [id*="captcha"], iframe[src*="captcha"], [class*="challenge"], [class*="verify"]'
        )).filter(visible);
        const alertText = nodes.map((el) => el.innerText || el.textContent || '').join(' ').toLowerCase();
        const composer = document.querySelector('textarea.message-input-textarea, textarea, [contenteditable="true"]');
        return /captcha|verify|unusual activity|access denied|机器人|安全检查|滑块/.test(alertText) ||
          (!composer && /captcha|verify your browser|unusual activity|access denied|机器人|安全检查|滑块/.test(body));
      };
      const loginRequired = () => {
        const composer = document.querySelector('textarea.message-input-textarea, textarea, [contenteditable="true"]');
        const loginButton = Array.from(document.querySelectorAll('button,a,[role="button"]'))
          .some((el) => visible(el) && /sign in|log in|登录|注册/.test(labels(el)));
        return !composer || loginButton;
      };
      const findStop = () => Array.from(document.querySelectorAll(
        '.omni-button-content-btn, .message-input-right-button-send button, button.send-button, button.stop-button, .omni-button-content, button[type="submit"], button:has(svg), button, [role="button"]'
      )).find((el) => {
        if (!visible(el)) return false;
        const html = (el.innerHTML || '').toLowerCase();
        return /stop|停止/.test(labels(el)) ||
          /stop-button|icon-stop|fill-stop-011/.test(html);
      });
      const responseNodes = () => Array.from(document.querySelectorAll(
        '.markdown, .message-content, [class*="message-content"], .chat-response'
      )).filter(visible);
      let observer = null;
      let timer = null;
      let lastText = '';
      let lastChange = Date.now();
      let startedAt = Date.now();
      let generationStarted = false;
      let finished = false;
      const cleanup = () => {
        if (observer) observer.disconnect();
        if (timer) clearInterval(timer);
        if (window.__dshQwenCurrentId === id) {
          window.__dshQwenCurrentId = null;
        }
      };
      const fail = (code, message) => {
        if (finished) return;
        finished = true;
        cleanup();
        post({type: 'error', code: code, message: message});
      };
      if (typeof window.__dshQwenCancel === 'function' && window.__dshQwenCurrentId) {
        try { window.__dshQwenCancel(window.__dshQwenCurrentId); } catch (_) {}
      }
      window.__dshQwenCurrentId = id;
      window.__dshQwenCancel = (targetId) => {
        if (targetId !== id || finished) return;
        const stop = findStop();
        if (stop) stop.click();
        finished = true;
        cleanup();
        post({type: 'cancelled'});
      };
      try {
        if (challengeText()) {
          fail('challenge_required', 'Qwen requires a manual browser check.');
          return;
        }
        if (loginRequired()) {
          fail('not_logged_in', 'Sign in to Qwen manually in the visible WebView.');
          return;
        }
        const oldNodes = responseNodes();
        if (oldNodes.length > 0) {
          const newChat = Array.from(document.querySelectorAll('button,[role="button"],a'))
            .find((el) => visible(el) && /new chat|new conversation|新建对话|新建聊天/i.test(labels(el)));
          if (!newChat) {
            fail('new_chat_control_not_found', 'Could not safely start a fresh Qwen Chat conversation.');
            return;
          }
          newChat.click();
          const clearStarted = Date.now();
          while (responseNodes().length > 0 && Date.now() - clearStarted < 5000) {
            await new Promise((resolve) => setTimeout(resolve, 200));
          }
          if (responseNodes().length > 0) {
            fail('new_chat_failed', 'Qwen Chat did not clear the previous conversation.');
            return;
          }
        }
        const composer = document.querySelector(
          'textarea.message-input-textarea, textarea, [contenteditable="true"]'
        );
        if (!composer || !visible(composer)) {
          fail('qwen_selector_not_found', 'Qwen Chat input was not found in the visible page.');
          return;
        }
        composer.focus();
        if (composer instanceof HTMLTextAreaElement || composer instanceof HTMLInputElement) {
          const proto = Object.getPrototypeOf(composer);
          const setter = Object.getOwnPropertyDescriptor(proto, 'value')?.set;
          if (setter) setter.call(composer, prompt);
          else composer.value = prompt;
        } else {
          composer.textContent = prompt;
        }
        composer.dispatchEvent(new Event('input', {bubbles: true}));
        composer.dispatchEvent(new Event('change', {bubbles: true}));
        await new Promise((resolve) => setTimeout(resolve, 350));
        const primarySend = document.querySelector(
          '.omni-button-content-btn, .message-input-right-button-send button, button.send-button, button[type="submit"], .omni-button-content'
        );
        const send = primarySend && visible(primarySend)
          ? primarySend
          : Array.from(document.querySelectorAll('button:has(svg),button,[role="button"]'))
              .find((el) => visible(el) && /send|отправить|发送/.test(labels(el)));
        if (!send || !visible(send)) {
          fail('qwen_selector_not_found', 'Qwen Chat send button was not found.');
          return;
        }
        send.click();
        startedAt = Date.now();
        lastChange = startedAt;
        post({type: 'started'});
        const scan = () => {
          if (finished) return;
          if (challengeText()) {
            fail('challenge_required', 'Qwen requires a manual browser check.');
            return;
          }
          const alerts = Array.from(document.querySelectorAll(
            '[role="alert"], [aria-live="assertive"], [class*="toast"], [class*="notification"], [class*="error"]'
          )).filter(visible).map((el) => el.innerText || el.textContent || '').join(' ').toLowerCase();
          if (/reached the limit|usage limit|too many requests|rate limit/.test(alerts)) {
            fail('rate_limited', 'Qwen Chat reports an account usage or rate limit.');
            return;
          }
          const stop = findStop();
          if (!generationStarted) {
            if (!stop) {
              if (Date.now() - startedAt > 15000) {
                fail('generation_not_started', 'Qwen Chat did not enter its generation state.');
              }
              return;
            }
            generationStarted = true;
            lastChange = Date.now();
          }
          const nodes = responseNodes();
          if (nodes.length === 0) return;
          const node = nodes[nodes.length - 1];
          if (node.closest('[data-role="user"], [data-message-role="user"], .user-message, .message-user, .human-message')) return;
          const text = (node.innerText || node.textContent || '').trim();
          const normalizedText = text.replace(/\s+/g, ' ').trim();
          const normalizedPrompt = prompt.replace(/\s+/g, ' ').trim();
          if (normalizedText === normalizedPrompt) return;
          if (text && text !== lastText) {
            if (lastText.length === 0 || text.startsWith(lastText)) {
              const delta = text.substring(lastText.length);
              lastText = text;
              lastChange = Date.now();
              if (delta) post({type: 'delta', text: delta});
            } else {
              fail('response_rewritten', 'Qwen rewrote already streamed text; retry this request.');
              return;
            }
          }
          if (!stop && generationStarted && lastText.length > 0 &&
              Date.now() - lastChange > 1400 && Date.now() - startedAt > 1000) {
            finished = true;
            cleanup();
            post({type: 'done'});
          }
          if (Date.now() - startedAt > 180000) {
            fail('generation_timeout', 'Qwen Chat response timed out.');
          }
        };
        observer = new MutationObserver(scan);
        observer.observe(document.body, {subtree: true, childList: true, characterData: true});
        timer = setInterval(scan, 250);
        scan();
      } catch (error) {
        fail('qwen_ui_error', String(error?.message || error));
      }
    })();''';
  }
}
