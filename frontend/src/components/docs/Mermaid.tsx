import { useEffect, useId, useState } from "react";

/** Renders a Mermaid diagram. The library is loaded only when a diagram is on the page. */
const Mermaid = ({ chart }: { chart: string }) => {
  const id = useId().replace(/:/g, "");
  const [svg, setSvg] = useState<string | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let cancelled = false;
    const dark = document.documentElement.classList.contains("dark");
    import("mermaid")
      .then(async ({ default: mermaid }) => {
        mermaid.initialize({ startOnLoad: false, theme: dark ? "dark" : "neutral", fontFamily: "inherit" });
        const { svg } = await mermaid.render(`mermaid-${id}`, chart);
        if (!cancelled) setSvg(svg);
      })
      .catch(() => !cancelled && setFailed(true));
    return () => {
      cancelled = true;
    };
  }, [chart, id]);

  if (failed) return <pre><code>{chart}</code></pre>;
  if (!svg) return <div className="h-40 animate-pulse rounded-md bg-muted" aria-label="Loading diagram" />;
  return (
    <div
      className="not-prose my-6 flex justify-center overflow-x-auto rounded-md border bg-card p-4 [&_svg]:max-w-full"
      dangerouslySetInnerHTML={{ __html: svg }}
    />
  );
};

export default Mermaid;
