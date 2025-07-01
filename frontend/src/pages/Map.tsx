import React, { useState, Suspense } from "react";
import { useLocation } from "react-router-dom";
import { Skeleton } from "@/components/ui/skeleton";
import RouteMap from "@/components/map/RouteMap";
import Layout from "../layouts/Layout";

const StaticMapPage: React.FC = () => {
  const location = useLocation();
  const { prediction, shipData } = location.state || {
    prediction: null,
    shipData: [],
  };

  const [isSeaMapVisible, setIsSeaMapVisible] = useState(true);

  return (
    <Layout
      shipData={shipData || []}
      prediction={prediction}
      isSeaMapVisible={isSeaMapVisible}
      setIsSeaMapVisible={setIsSeaMapVisible}
    >
      <Suspense fallback={<Skeleton className="h-full w-full" />}>
        <div className="h-full w-full">
          <RouteMap
            shipData={shipData}
            isSeaMapVisible={isSeaMapVisible}
            prediction={prediction}
          />
        </div>
      </Suspense>
    </Layout>
  );
};

export default StaticMapPage;
