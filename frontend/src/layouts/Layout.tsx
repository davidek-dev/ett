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
    <SidebarProvider className="bg-sidebar">
      <AppSidebar
        shipData={shipData}
        prediction={prediction}
        isSeaMapVisible={isSeaMapVisible}
        setIsSeaMapVisible={setIsSeaMapVisible}
      />
      <SidebarTrigger />

      <SidebarInset className="relative">{children}</SidebarInset>
    </SidebarProvider>
  );
}
