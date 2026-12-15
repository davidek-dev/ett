import { useEffect, useState } from "react";
import { Download, Play } from "lucide-react";
import { Button } from "@/components/ui/button";
import { usePredictionContext } from "@/hooks/usePredictionContext";
import type { SampleEntry } from "@/types";
import { asset } from "@/lib/api";

/**
 * Demo mode: real AIS messages from trips the models never saw during training.
 * Visitors can run one directly or download it and upload it themselves.
 */
const DemoSamples = () => {
  const { runSample, loading } = usePredictionContext();
  const [samples, setSamples] = useState<SampleEntry[]>([]);

  useEffect(() => {
    fetch(asset("samples/index.json"))
      .then((r) => (r.ok ? r.json() : []))
      .then(setSamples)
      .catch(() => setSamples([]));
  }, []);

  if (samples.length === 0) return null;

  return (
    <section className="w-full space-y-4" aria-labelledby="demo-heading">
      <div className="text-center space-y-1">
        <h2 id="demo-heading" className="text-xl font-semibold">
          No AIS file at hand? Try a sample voyage
        </h2>
        <p className="text-sm text-muted-foreground">
          Each sample is one AIS message from a held-out test trip. Run it
          directly, or download the CSV and drop it into the upload field.
        </p>
      </div>
      <ul className="grid gap-3 sm:grid-cols-2">
        {samples.map((s) => (
          <li
            key={s.file}
            className="flex items-center justify-between gap-3 rounded-lg border p-4"
          >
            <div className="min-w-0">
              <p className="font-medium truncate">{s.label}</p>
              <p className="text-sm text-muted-foreground truncate">
                {s.ship ? `${s.ship} - ` : ""}
                {Math.round(s.progress * 100)}% of the route covered
              </p>
            </div>
            <div className="flex shrink-0 gap-2">
              <Button
                size="sm"
                variant="secondary"
                disabled={loading}
                onClick={() => void runSample(s)}
              >
                <Play className="mr-1 h-4 w-4" aria-hidden />
                Run
              </Button>
              <Button size="sm" variant="ghost" asChild>
                <a href={asset(`samples/${s.file}`)} download={s.file} aria-label={`Download ${s.file}`}>
                  <Download className="h-4 w-4" aria-hidden />
                </a>
              </Button>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
};

export default DemoSamples;
