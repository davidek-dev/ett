import { useEffect, useState } from "react";
import { Download, Loader2 } from "lucide-react";
import { usePredictionContext } from "@/hooks/usePredictionContext";
import { asset } from "@/lib/api";
import type { SampleEntry } from "@/types";

/**
 * Demo mode: real AIS messages from trips the models never saw during training.
 * Styled like the navigation menu panels: a quiet list where the whole entry runs the sample
 * and a small icon downloads the CSV for a manual upload.
 */
const DemoSamples = () => {
  const { runSample, loading } = usePredictionContext();
  const [samples, setSamples] = useState<SampleEntry[]>([]);
  const [active, setActive] = useState<string | null>(null);

  useEffect(() => {
    fetch(asset("samples/index.json"))
      .then((r) => (r.ok ? r.json() : []))
      .then(setSamples)
      .catch(() => setSamples([]));
  }, []);

  if (samples.length === 0) return null;

  const run = async (sample: SampleEntry) => {
    setActive(sample.file);
    await runSample(sample);
    setActive(null);
  };

  return (
    <section className="mt-6 w-full" aria-labelledby="demo-heading">
      <div className="mb-3 px-1">
        <h2 id="demo-heading" className="text-sm font-medium">
          No AIS file at hand? Try a sample voyage
        </h2>
        <p className="text-sm text-muted-foreground">
          Messages from test trips the models never saw. Select one to run it, or download the
          CSV and upload it above.
        </p>
      </div>

      <ul className="grid gap-1 rounded-md bg-popover p-3 text-popover-foreground shadow md:grid-cols-2">
        {samples.map((s) => (
          <li key={s.file} className="group relative">
            <button
              type="button"
              disabled={loading}
              onClick={() => void run(s)}
              className="block w-full select-none space-y-1 rounded-md p-3 pr-12 text-left leading-none outline-none transition-colors hover:bg-accent hover:text-accent-foreground focus-visible:bg-accent disabled:cursor-wait"
            >
              <div className="flex items-center gap-2 text-base font-medium leading-none">
                {s.label}
                {active === s.file && <Loader2 className="h-3.5 w-3.5 animate-spin" aria-label="Running" />}
              </div>
              <p className="text-sm leading-snug text-muted-foreground">
                {s.ship ? `${s.ship}, ` : ""}
                {Math.round(s.progress * 100)}% of the route covered
              </p>
            </button>
            <a
              href={asset(`samples/${s.file}`)}
              download={s.file}
              aria-label={`Download ${s.file}`}
              title="Download CSV"
              className="absolute right-2 top-1/2 -translate-y-1/2 rounded-md p-2 text-muted-foreground opacity-60 transition hover:bg-background/40 hover:text-foreground hover:opacity-100 focus-visible:opacity-100 group-hover:opacity-100"
            >
              <Download className="h-4 w-4" aria-hidden />
            </a>
          </li>
        ))}
      </ul>
    </section>
  );
};

export default DemoSamples;
