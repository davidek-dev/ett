import { Button } from "@/components/ui/button";
import { Loader2 } from "lucide-react";

interface ActionButtonsProps {
  fileName: string | null;
  loading: boolean;
  handlePredict: () => void;
  handleClear: () => void;
}

const ActionButtons = ({
  fileName,
  loading,
  handlePredict,
  handleClear,
}: ActionButtonsProps) => {
  if (!fileName) return null;

  return (
    <div className="flex items-center justify-center space-x-4 mt-4">
      <p className="text-md text-muted-foreground">
        Selected File:<b> {fileName}</b>
      </p>
      <Button
        onClick={handlePredict}
        disabled={loading}
        className="text-md"
        variant="secondary"
      >
        {loading ? (
          <>
            <Loader2 className="mr-2 h-4 w-4 animate-spin" />
            Please wait
          </>
        ) : (
          "Predict"
        )}
      </Button>
      <Button
        onClick={handleClear}
        variant="ghost"
        className="border text-md text-muted-foregroundborder-muted-foreground"
        disabled={loading}
      >
        Clear
      </Button>
    </div>
  );
};

export default ActionButtons;
