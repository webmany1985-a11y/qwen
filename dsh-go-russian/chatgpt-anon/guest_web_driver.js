(() => {
  if (window.__dshAnonGuestDriver) {
    window.__dshAnonGuestDriver.inspect();
    return;
  }

  const composerSelectors = [
    '#mobile-composer-prompt',
    '#prompt-textarea',
    'textarea[placeholder]',
    '[contenteditable="true"][data-placeholder]',
    '[contenteditable="true"]',
  ];
  const sendSelectors = [
    'button[data-testid="send-button"]',
    'button[aria-label="Send prompt"]',
    'button[aria-label="Send message"]',
  ];
  const stopSelectors = [
    'button[data-testid="stop-button"]',
    'button[aria-label*="Stop generating"]',
    'button[aria-label*="Stop"]',
  ];
  const assistantSelector = '[data-message-author-role="assistant"]';
  const challengePattern = /(verify you are human|checking your browser|just a moment|security check|complete the challenge|unusual activity)/i;

  let active = null;
  let pollHandle = null;

  function emit(payload) {
    try {
      if (window.DshAnon && typeof window.DshAnon.postMessage === 'function') {
        window.DshAnon.postMessage(JSON.stringify(payload));
      }
    } catch (_) {
      // The page may be navigating; the next page load will re-install the driver.
    }
  }

  function visible(element) {
    if (!element || !element.isConnected) return false;
    const style = window.getComputedStyle(element);
    return style.display !== 'none' && style.visibility !== 'hidden' &&
      element.getClientRects().length > 0;
  }

  function firstVisible(selectors) {
    for (const selector of selectors) {
      const element = document.querySelector(selector);
      if (visible(element)) return element;
    }
    return null;
  }

  function findComposer() {
    return firstVisible(composerSelectors);
  }

  function findSendButton() {
    return firstVisible(sendSelectors);
  }

  function findStopButton() {
    return firstVisible(stopSelectors);
  }

  function assistantNodes() {
    return Array.from(document.querySelectorAll(assistantSelector));
  }

  function messageId(element) {
    if (!element) return null;
    return element.getAttribute('data-message-id') ||
      element.closest('[data-message-id]')?.getAttribute('data-message-id') ||
      null;
  }

  function assistantText(element) {
    if (!element) return '';
    const content = element.querySelector('.markdown, [data-message-content], [data-testid="message-content"]') || element;
    return (content.innerText || content.textContent || '').trim();
  }

  function pageText() {
    return (document.body?.innerText || '').slice(0, 12000);
  }

  function challengeDetected() {
    return challengePattern.test(pageText());
  }

  function inspect() {
    const composer = findComposer();
    const challenge = challengeDetected();
    const state = {
      type: 'driverStatus',
      ready: !!composer && !challenge,
      challenge,
      url: location.href.split('?')[0],
      title: document.title || '',
    };
    emit(state);
    return state;
  }

  function setComposerValue(element, text) {
    element.focus();
    if (element instanceof HTMLTextAreaElement) {
      const setter = Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value')?.set;
      if (setter) setter.call(element, text);
      else element.value = text;
    } else if (element instanceof HTMLInputElement) {
      const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value')?.set;
      if (setter) setter.call(element, text);
      else element.value = text;
    } else {
      element.textContent = text;
    }
    element.dispatchEvent(new InputEvent('input', {
      bubbles: true,
      inputType: 'insertText',
      data: text,
    }));
    element.dispatchEvent(new Event('change', { bubbles: true }));
  }

  function clearPoll() {
    if (pollHandle !== null) {
      clearInterval(pollHandle);
      pollHandle = null;
    }
  }

  function finish(type, extra = {}) {
    clearPoll();
    if (!active) return;
    const current = active;
    active = null;
    emit({
      type,
      requestId: current.requestId,
      text: current.lastText,
      conversationUrl: location.href.split('?')[0],
      assistantMessageId: current.assistantMessageId,
      ...extra,
    });
  }

  async function send({ requestId, prompt }) {
    if (active) {
      emit({ type: 'error', requestId, code: 'browser_busy', message: 'The guest browser is already generating a response.' });
      return;
    }
    if (typeof prompt !== 'string' || prompt.trim().length === 0) {
      emit({ type: 'error', requestId, code: 'empty_prompt', message: 'The prompt is empty.' });
      return;
    }
    if (challengeDetected()) {
      emit({ type: 'needsInteraction', requestId, reason: 'challenge', message: 'Complete the visible browser check, then retry.' });
      return;
    }
    const composer = findComposer();
    if (!composer) {
      emit({ type: 'needsInteraction', requestId, reason: 'composer_missing', message: 'The guest page needs user interaction before it can accept a message.' });
      return;
    }

    const beforeNodes = assistantNodes();
    const beforeId = messageId(beforeNodes[beforeNodes.length - 1]);
    active = {
      requestId,
      beforeId,
      lastText: '',
      lastChangeAt: Date.now(),
      startedAt: Date.now(),
      assistantMessageId: null,
      sawAssistant: false,
    };

    setComposerValue(composer, prompt);
    const sendButton = findSendButton();
    if (!sendButton) {
      finish('error', { code: 'send_button_missing', message: 'The ChatGPT send button was not found.' });
      return;
    }
    sendButton.click();
    emit({ type: 'started', requestId });

    pollHandle = setInterval(() => {
      if (!active) {
        clearPoll();
        return;
      }
      const elapsed = Date.now() - active.startedAt;
      if (elapsed > 180000) {
        finish('error', { code: 'response_timeout', message: 'The guest browser did not finish within three minutes.' });
        return;
      }
      if (active.cancelled) {
        finish('cancelled');
        return;
      }
      if (challengeDetected()) {
        finish('needsInteraction', { reason: 'challenge', message: 'A browser check appeared during generation.' });
        return;
      }

      const nodes = assistantNodes();
      const last = nodes[nodes.length - 1];
      const currentId = messageId(last);
      if (!last || (currentId && currentId === active.beforeId && nodes.length <= beforeNodes.length)) {
        return;
      }
      active.sawAssistant = true;
      if (currentId) active.assistantMessageId = currentId;
      const text = assistantText(last);
      if (text !== active.lastText) {
        const previous = active.lastText;
        if (text.startsWith(previous)) {
          const delta = text.slice(previous.length);
          if (delta) emit({ type: 'delta', requestId: active.requestId, text: delta });
        } else {
          emit({ type: 'reset', requestId: active.requestId, text });
        }
        active.lastText = text;
        active.lastChangeAt = Date.now();
      }

      const generating = !!findStopButton();
      if (active.sawAssistant && text.length > 0 && !generating && Date.now() - active.lastChangeAt > 1500) {
        finish('done');
      }
    }, 250);
  }

  function cancel(requestId) {
    if (!active || (requestId && active.requestId !== requestId)) return false;
    active.cancelled = true;
    const stopButton = findStopButton();
    if (stopButton) stopButton.click();
    return true;
  }

  window.__dshAnonGuestDriver = { inspect, send, cancel };
  const initialStatus = inspect();
  emit({
    type: 'driverReady',
    ready: initialStatus.ready,
    challenge: initialStatus.challenge,
    url: initialStatus.url,
    title: initialStatus.title,
  });

  // Notify the native host when a manual browser check completes or the
  // composer becomes available. This observes the official page only; it
  // does not inspect cookies, call private endpoints, or create proof tokens.
  let inspectTimer = null;
  const readinessObserver = new MutationObserver(() => {
    if (active || inspectTimer !== null) return;
    inspectTimer = setTimeout(() => {
      inspectTimer = null;
      inspect();
    }, 350);
  });
  if (document.documentElement) {
    readinessObserver.observe(document.documentElement, {
      childList: true,
      subtree: true,
      characterData: true,
    });
  }
})();
