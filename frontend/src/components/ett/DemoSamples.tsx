import { useEffect, useMemo, useState } from "react";
import { Download, Loader2 } from "lucide-react";
import {
  NavigationMenu,
  NavigationMenuContent,
  NavigationMenuItem,
  NavigationMenuList,
  NavigationMenuTrigger,
} from "@/components/ui/navigation-menu";
import { usePredictionContext } from "@/hooks/usePredictionContext";
import { asset } from "@/lib/api";
import type { SampleEntry } from "@/types";

/**
 * Demo mode: real AIS messages from trips the models never saw during training.
 * One menu per route, built like the header navigation: hover or click a route to see its
 * sample voyages, select one to run it, or download the CSV for a manual upload.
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

  const routes = useMemo(() => {
    const groups = new Map<string, SampleEntry[]>();
    for (const s of samples) groups.set(s.label, [...(groups.get(s.label) ?? []), s]);
    return [...groups.entries()];
  }, [samples]);

  if (routes.length === 0) return null;

  const run = async (sample: SampleEntry) => {
    setActive(sample.file);
    await runSample(sample);
    setActive(null);
  };

  return (
    <section className="mt-6 flex w-full flex-col items-center gap-2" aria-labelledby="demo-heading">
      <p id="demo-heading" className="text-sm text-muted-foreground">
        No AIS file at hand? Try a sample voyage from a test trip the models never saw:
      </p>

      <NavigationMenu>
        <NavigationMenuList className="gap-2">
          {routes.map(([label, entries]) => (
            <NavigationMenuItem key={label}>
              <NavigationMenuTrigger>{label}</NavigationMenuTrigger>
              <NavigationMenuContent>
                <ul className="grid w-[320px] gap-1 p-3 md:w-[380px]">
                  {entries.map((s) => (
                    <li key={s.file} className="group relative">
                      <button
                        type="button"
                        disabled={loading}
                        onClick={() => void run(s)}
                        className="block w-full select-none space-y-1 rounded-md p-3 pr-12 text-left leading-none outline-none transition-colors hover:bg-accent hover:text-accent-foreground focus-visible:bg-accent disabled:cursor-wait"
                      >
                        <div className="flex items-center gap-2 text-base font-medium leading-none">
                          {s.ship || "Unnamed vessel"}
                          {active === s.file && (
                            <Loader2 className="h-3.5 w-3.5 animate-spin" aria-label="Running" />
                          )}
                        </div>
                        <p className="text-sm leading-snug text-muted-foreground">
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
              </NavigationMenuContent>
            </NavigationMenuItem>
          ))}
        </NavigationMenuList>
      </NavigationMenu>
    </section>
  );
};

export default DemoSamples;
