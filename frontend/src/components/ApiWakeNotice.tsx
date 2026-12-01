/**
 * Banner shown while any API request has been pending for a few seconds,
 * which on the hosted demo almost always means the free-tier API server is
 * waking up from sleep.
 */
import { useSyncExternalStore } from "react";
import { hasSlowRequests, subscribeToSlowRequests } from "../api/client";

export function ApiWakeNotice() {
  const slow = useSyncExternalStore(subscribeToSlowRequests, hasSlowRequests);
  if (!slow) return null;

  return (
    <div className="wake-notice" role="status">
      Waking up the API server. The demo runs on a free tier that sleeps when idle, so the
      first request can take up to a minute.
    </div>
  );
}
