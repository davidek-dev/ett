/* eslint-disable @typescript-eslint/no-unused-vars -- "node" is split off the props on purpose */
import ReactMarkdown, { defaultUrlTransform } from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeHighlight from "rehype-highlight";
import "highlight.js/styles/github-dark-dimmed.css";
import Mermaid from "@/components/docs/Mermaid";
import readme from "../../../README.md?raw";

const REPO = "https://github.com/davidek-dev/ett";

/** Relative links in the README point to files in the repository; open those on GitHub. */
const toRepoUrl = (url: string) => {
  if (/^(https?:|mailto:|#)/.test(url)) return defaultUrlTransform(url);
  const path = url.replace(/^\.?\//, "");
  return `${REPO}/${path.endsWith("/") || !path.includes(".") ? "tree" : "blob"}/main/${path}`;
};

type HastNode = { type: string; value?: string; children?: HastNode[]; properties?: { className?: unknown } };

const textOf = (node: HastNode | undefined): string =>
  !node ? "" : node.type === "text" ? (node.value ?? "") : (node.children ?? []).map(textOf).join("");

const Docs = () => (
  <div className="mx-auto max-w-4xl px-6 pt-8 pb-16">
    <article
      className="prose prose-neutral max-w-none dark:prose-invert
        prose-headings:scroll-mt-24 prose-a:text-primary prose-a:no-underline hover:prose-a:underline
        prose-code:before:content-none prose-code:after:content-none
        prose-code:rounded prose-code:bg-foreground/10 prose-code:text-foreground prose-code:px-1.5 prose-code:py-0.5 prose-code:font-normal
        prose-pre:border prose-pre:bg-[#22272e] prose-pre:p-0
        prose-table:text-sm prose-th:text-left"
    >
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        rehypePlugins={[[rehypeHighlight, { detect: false, ignoreMissing: true }]]}
        urlTransform={toRepoUrl}
        components={{
          a: ({ node: _node, href, ...props }) => (
            <a href={href} {...(href?.startsWith("http") ? { target: "_blank", rel: "noreferrer" } : {})} {...props} />
          ),
          pre: ({ node, children, ...props }) => {
            const code = (node as HastNode | undefined)?.children?.[0];
            const classes = code?.properties?.className;
            if (Array.isArray(classes) && classes.includes("language-mermaid")) {
              return <Mermaid chart={textOf(code).trim()} />;
            }
            return (
              <pre className="overflow-x-auto [&>code]:block [&>code]:bg-transparent [&>code]:p-4" {...props}>
                {children}
              </pre>
            );
          },
        }}
      >
        {readme}
      </ReactMarkdown>
    </article>
  </div>
);

export default Docs;
