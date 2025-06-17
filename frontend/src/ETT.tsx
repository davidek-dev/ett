
import { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import axios, { AxiosError } from 'axios';
import {
  Table,
  TableBody,
  TableCaption,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"


interface Prediction {
  estimated_travel_time: number;
  unit: string;
}

function ETT() {
  const [file, setFile] = useState<File | null>(null);
  const [prediction, setPrediction] = useState<Prediction | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);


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
        setFile(acceptedFiles[0]);
        setPrediction(null);
        setError('');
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
    <div className="container mx-auto p-4 flex flex-col items-center gap-6 max-w-5xl w-full"> {/* Geändert */}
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

      {file && !loading && <p className="text-sm text-gray-300 text-center">Ausgewählte Datei: <strong className="text-white">{file.name}</strong></p>} {/* Sicherstellen, dass dies auch zentriert ist, falls nicht schon geschehen */}
 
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

      <Table>
        <TableCaption>Eine Liste Ihrer letzten Rechnungen.</TableCaption>
        <TableHeader>
          <TableRow>
            <TableHead className="w-[100px]">Rechnung</TableHead>
            <TableHead>Status</TableHead>
            <TableHead>Methode</TableHead>
            <TableHead className="text-right">Betrag</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          <TableRow>
            <TableCell className="font-medium">INV001</TableCell>
            <TableCell>Bezahlt</TableCell>
            <TableCell>Kreditkarte</TableCell>
            <TableCell className="text-right">250,00 €</TableCell>
          </TableRow>
        </TableBody>
      </Table>
    </div>
  );
}

export default ETT;
