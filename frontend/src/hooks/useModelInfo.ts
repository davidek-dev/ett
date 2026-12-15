import { useEffect, useState } from "react";
import { apiUrl } from "@/lib/api";
import type { RouteModelInfo } from "@/types";

/** Held-out test metrics and weights for one route, from /api/models. */
export const useModelInfo = (route: string | undefined) => {
  const [info, setInfo] = useState<RouteModelInfo | null>(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    if (!route) return;
    let cancelled = false;
    fetch(apiUrl("/api/models"))
      .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then((body: { routes: RouteModelInfo[] }) => {
        if (!cancelled) setInfo(body.routes.find((r) => r.route === route) ?? null);
      })
      .catch(() => !cancelled && setError(true));
    return () => {
      cancelled = true;
    };
  }, [route]);

  return { info, error };
};
