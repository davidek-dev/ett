import React from "react";
import {
  SidebarProvider,
  SidebarTrigger,
  SidebarInset,
} from "@/components/ui/sidebar";
import { AppSidebar } from "@/components/sidebar/MapSidebar";
import type { ShipData } from "@/types";

interface LayoutProps {
  children: React.ReactNode;
  shipData: ShipData[];
  prediction: { total: number; remaining: number };
  isSeaMapVisible: boolean;
  setIsSeaMapVisible: (visible: boolean) => void;
}

export default function Layout({
  children,
  shipData,
  prediction,
  isSeaMapVisible,
  setIsSeaMapVisible,
}: LayoutProps) {
  return (
    // Exactly the viewport below the 88px header: the page itself never scrolls, only the
    // map pans and the sidebar details scroll.
    <SidebarProvider className="bg-sidebar h-[calc(100svh-88px)] min-h-0 overflow-hidden">
      <AppSidebar
        shipData={shipData}
        prediction={prediction}
        isSeaMapVisible={isSeaMapVisible}
        setIsSeaMapVisible={setIsSeaMapVisible}
      />
      <SidebarTrigger />

      <SidebarInset className="relative min-h-0 overflow-hidden">{children}</SidebarInset>
    </SidebarProvider>
  );
}
