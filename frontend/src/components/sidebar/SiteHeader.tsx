import { SidebarIcon } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Separator } from "@/components/ui/separator";
import { useSidebar } from "@/components/ui/sidebar";

export function SiteHeader() {
  const { toggleSidebar } = useSidebar();

  return (
    <header className="bg-sidebar sticky top-0 z-10 flex py-5 items-center border-b">
      <div className="flex h-[--header-height] items-center gap-2 px-4">
        <Button
          className="h-8 w-8 lg:hidden "
          variant="ghost"
          size="icon"
          onClick={toggleSidebar}
        >
          <SidebarIcon className="h-5 " />
        </Button>
        <Separator orientation="vertical" className=" h-4 lg:hidden" />
        <h2 className="font-semibold text-center">Map Visualization</h2>
      </div>
    </header>
  );
}
