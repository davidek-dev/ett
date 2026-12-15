import { useEffect, useState } from "react";
import { apiUrl } from "@/lib/api";

export type BackendStatus = "checking" | "ready" | "starting" | "offline";

/**
 * Pings /api/health on page load. The backend scales to zero, so the first request also wakes
 * it up; by the time a visitor has picked a file the model server is usually warm.
 */
export const useBackendStatus = () => {
  const [status, setStatus] = useState<BackendStatus>("checking");

  useEffect(() => {
    let cancelled = false;
    let attempts = 0;

    const check = async () => {
      attempts += 1;
      try {
        const response = await fetch(apiUrl("/api/health"));
        if (cancelled) return;
        if (response.ok) return setStatus("ready");
        setStatus("starting");
      } catch {
        if (cancelled) return;
        setStatus(attempts < 6 ? "starting" : "offline");
      }
      if (attempts < 6) setTimeout(check, 5000);
    };

    void check();
    return () => {
      cancelled = true;
    };
  }, []);

  return status;
};
