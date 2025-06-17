import { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import axios, { AxiosError } from 'axios';
import { parse } from 'csv-parse/browser/esm'; 
import {
  Table,
  TableBody,
  TableCaption,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";

interface Prediction {
  estimated_travel_time: number;
  unit: string;
}

interface CsvTableProps {
  headers: string[];
  rows: string[][];
}

function CsvTable({ headers, rows }: CsvTableProps) {
  return (
    <div className="w-full mt-6">
      <h3 className="text-xl font-bold mb-2">Vorschau der CSV-Daten</h3>
      <Table>
        <TableCaption>Dies ist eine Vorschau der ersten Zeilen Ihrer hochgeladenen Datei.</TableCaption>
        <TableHeader>
          <TableRow>
            {headers.map((header, index) => (
              <TableHead key={index}>{header}</TableHead>
            ))}
          </TableRow>
        </TableHeader>
        <TableBody>
          {rows.map((row, rowIndex) => (
            <TableRow key={rowIndex}>
              {row.map((cell, cellIndex) => (
                <TableCell key={cellIndex}>{cell}</TableCell>
              ))}
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  );
}


function ETT() {
  const [file, setFile] = useState<File | null>(null);
  const [prediction, setPrediction] = useState<Prediction | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [tableHeaders, setTableHeaders] = useState<string[]>([]);
  const [tableRows, setTableRows] = useState<string[][]>([]);

  const formatTravelTime = (totalMinutes: number): string => {
    if (totalMinutes < 0) {
      return "Ungültige Zeit";
    }
    const totalSeconds = Math.floor(totalMinutes * 60);
    const hours = Math.floor(totalSeconds / 3600);
    const remainingSecondsAfterHours = totalSeconds % 3600;
    const minutes = Math.floor(remainingSecondsAfterHours / 60);
    const seconds = remainingSecondsAfterHours % 60; 
    return `${hours} Stunden, ${minutes} Minuten und ${seconds} Sekunden`;
  };

  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles && acceptedFiles.length > 0) {
      const selectedFile = acceptedFiles[0];
      setFile(selectedFile);
      setPrediction(null);
      setError('');
      setTableHeaders([]);
      setTableRows([]);
      const reader = new FileReader();

      reader.onload = () => {
        const fileContent = reader.result as string;
        parse(fileContent, {}, (err, records) => {
          if (err) {
            setError(`Fehler beim Parsen der CSV-Datei: ${err.message}`);
            return;
          }
          if (records && records.length > 0) {
            setTableHeaders(records[0]); 
            setTableRows(records.slice(1, 11)); 
          }
        });
      };

      reader.onerror = () => {
        setError('Fehler beim Lesen der Datei.');
      };
      
      reader.readAsText(selectedFile);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'text/csv': ['.csv'] },
    multiple: false,
    disabled: loading 
  });

  const handleSubmit = async () => {
    if (!file) {
      setError('Bitte wählen Sie zuerst eine Datei aus.');
      return;
    }
    setLoading(true);
    setError('');
    setPrediction(null);
    const formData = new FormData();
    formData.append('file', file);
    try {
      const response = await axios.post('/api/predict', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setPrediction(response.data);
    } catch (err) {
      let errorMessage = 'Ein unerwarteter Fehler ist aufgetreten.';
      if (axios.isAxiosError(err)) {
        const axiosError = err as AxiosError<{ detail?: string }>;
        errorMessage = axiosError.response?.data?.detail || axiosError.message || errorMessage;
      } else if (err instanceof Error) {
        errorMessage = err.message;
      }
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container mx-auto p-4 flex flex-col items-center gap-6 max-w-5xl w-full">
      <h2 className="text-3xl font-bold mb-4 text-center">Reisezeit-Vorhersage</h2>
      <p className="mb-4 text-center">Lade eine CSV-Datei mit den AES-Daaten hoch, um die voraussichtliche Reisezeit(ETT) zu berechnen.</p>

      <div 
        {...getRootProps({ 
          className: `w-full p-10 border-2 border-dashed rounded-lg text-center cursor-pointer transition-colors duration-300 
          ${loading ? 'border-gray-700 bg-gray-800 text-gray-500 cursor-not-allowed' : 
            isDragActive ? 'border-blue-500 bg-gray-600' : 'border-gray-600 bg-gray-700 hover:border-blue-500 hover:bg-gray-600'}
          ${loading ? 'cursor-not-allowed' : ''}`
        })}
      >
        <input {...getInputProps()} />
        {loading ? <p className="m-0 text-lg">Verarbeite...</p> : <p className="m-0 text-lg">CSV-Datei hierher ziehen oder klicken, um sie auszuwählen</p>}
      </div>

      {file && !loading && <p className="text-sm text-gray-300 text-center">Ausgewählte Datei: <strong className="text-white">{file.name}</strong></p>}
 
      <button 
        onClick={handleSubmit} 
        disabled={loading || !file}
        className="rounded-lg border border-transparent px-6 py-3 text-lg font-medium bg-amber-100 cursor-pointer transition-colors duration-200 hover:border-blue-500 hover:bg-gray-600 disabled:bg-gray-800 disabled:border-gray-700 disabled:text-gray-500 disabled:cursor-not-allowed"
      >
        {loading ? 'Analysiere...' : 'Vorhersage starten'}
      </button>

      {loading && (
        <div className="border-4 border-gray-200 border-t-blue-500 rounded-full w-10 h-10 animate-spin"></div>
      )}
      {error && (
        <div className="text-red-400 bg-red-900 bg-opacity-50 p-3 rounded-lg border border-red-400 max-w-[90%] break-words text-center">
          Fehler: {error}
        </div>
      )}
      
      {prediction && (
        <div className="mt-4 p-6 bg-slate-700 border border-blue-500 rounded-lg w-full text-center">
          <h3 className="mt-0 text-blue-200 text-xl">Ergebnis der Vorhersage:</h3>
          <p className="text-4xl font-bold text-white my-2">
            {formatTravelTime(prediction.estimated_travel_time)}
          </p>
        </div>
      )}

      {tableHeaders.length > 0 && (
        <CsvTable headers={tableHeaders} rows={tableRows} />
      )}
    </div>
  );
}

export default ETT;