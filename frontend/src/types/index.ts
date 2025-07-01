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
