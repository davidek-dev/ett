/* eslint-disable @typescript-eslint/no-unused-vars */
import ReactMarkdown from "react-markdown";
import readme from "../../../README.md?raw";

const Docs = () => {

  return (
    <div className="mx-auto max-w-4xl px-6 pt-24 pb-12">
      <ReactMarkdown
        components={{
          h1: ({ node: _, ...props }) => (
            <h1 className="text-3xl font-bold mt-6 mb-4" {...props} />
          ),
          h2: ({ node: _, ...props }) => (
            <h2 className="text-2xl font-bold mt-5 mb-3" {...props} />
          ),
          h3: ({ node: _, ...props }) => (
            <h3 className="text-xl font-bold mt-4 mb-2" {...props} />
          ),
          h4: ({ node: _, ...props }) => (
            <h4 className="text-md font-bold mt-3 mb-2" {...props} />
          ),
        }}
      >
        {readme}
      </ReactMarkdown>
    </div>
  );
};

export default Docs;
