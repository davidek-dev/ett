import { useDropzone } from "react-dropzone";

interface FileUploadZoneProps {
  onDrop: (acceptedFiles: File[]) => void;
  loading: boolean;
}

const FileUploadZone = ({ onDrop, loading }: FileUploadZoneProps) => {
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "text/csv": [".csv"] },
    multiple: false,
    disabled: loading,
  });

  return (
    <div className="relative w-full overflow-hidden rounded-lg shadow-2xl shadow-accent/80">
      <div className="absolute top-1/2 left-1/4 w-40 h-40 bg-secondary rounded-full filter blur-3xl animate-move-blob-reverse "></div>
      <div className="absolute top-1/2 right-1/4 w-40 h-40 bg-primary/80 rounded-full filter blur-3xl animate-move-blob "></div>

      <div
        {...getRootProps({
          className: `w-full px-28 py-20 [@media(max-height:800px)]:py-12 hover:border-1 rounded-lg text-center cursor-pointer transition-colors duration-300 backdrop-blur-lg
          ${
            loading
              ? "bg-muted/50 text-muted-foreground cursor-not-allowed"
              : isDragActive
              ? "bg-primary/20"
              : "border-border hover:border-primary hover:bg-primary/10"
          }
          ${loading ? "cursor-not-allowed" : ""}`,
        })}
      >
        <input {...getInputProps()} />
        {loading ? (
          <p className="m-0 text-lg">Processing...</p>
        ) : (
          <p className="m-0 text-lg">
            Drag and drop a CSV file here or click to select one
          </p>
        )}
      </div>
    </div>
  );
};

export default FileUploadZone;
