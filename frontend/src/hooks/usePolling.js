import { useEffect } from 'react';

// Pass a stable callback. Changing it cancels the previous request and starts a new cycle.
export function usePolling(callback, interval, enabled) {
  useEffect(() => {
    if (!enabled) return;
    const controller = new AbortController();
    let timer;

    async function poll() {
      await callback(controller.signal);
      if (!controller.signal.aborted) timer = setTimeout(poll, interval);
    }

    poll();
    return () => {
      controller.abort();
      clearTimeout(timer);
    };
  }, [callback, interval, enabled]);
}
