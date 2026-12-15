import { useBackendStatus } from "@/hooks/useBackendStatus";
import { cn } from "@/lib/utils";

const LABELS = {
  checking: "Connecting to model server",
  starting: "Model server is starting (a few seconds after idle)",
  ready: "Model server ready",
  offline: "Model server unreachable",
} as const;

const BackendStatus = () => {
  const status = useBackendStatus();
  return (
    <p
      className="flex items-center justify-center gap-2 text-sm text-muted-foreground"
      role="status"
    >
      <span
        aria-hidden
        className={cn(
          "inline-block h-2 w-2 rounded-full",
          status === "ready" && "bg-green-500",
          (status === "checking" || status === "starting") && "bg-amber-500 animate-pulse",
          status === "offline" && "bg-red-500"
        )}
      />
      {LABELS[status]}
    </p>
  );
};

export default BackendStatus;
