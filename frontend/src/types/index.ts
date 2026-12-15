export interface ShipData {
  MMSI: number;

  StartPort: string;
  EndPort: string;

  Latitude: number;
  Longitude: number;

  StartLatitude: number;
  StartLongitude: number;

  EndLatitude: number;
  EndLongitude: number;

  [key: string]: string | number;
}

export interface ModelPrediction {
  key: string;
  label: string;
  prediction: number;
  weight: number;
}

export interface PredictResponse {
  route: string;
  estimated_travel_time: number;
  remaining_travel_time: number;
  journey_progress: number;
  unit: string;
  models: ModelPrediction[];
}

/** A demo AIS message from the held-out test set (see public/samples/index.json). */
export interface SampleEntry {
  file: string;
  route: string;
  label: string;
  ship: string;
  progress: number;
  actual_travel_time: number;
}

export interface Metrics {
  mae: number;
  rmse: number;
  r2: number;
}

export interface RouteModelInfo {
  route: string;
  models: {
    key: string;
    label: string;
    weight: number;
    size_bytes: number | null;
    test_metrics: Metrics | null;
  }[];
  ensemble_test_metrics: Metrics | null;
  error_by_progress: { from: number; to: number; mae: number; samples: number }[] | null;
  split: Record<string, string | number> | null;
  trained_at: string | null;
}
