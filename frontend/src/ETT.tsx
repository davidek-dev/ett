// frontend/src/ETT.tsx

import { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import axios, { AxiosError } from 'axios';
import './App.css'; 

interface Prediction {
  estimated_travel_time: number;
  unit: string;
}

function ETT() {
  const [file, setFile] = useState<File | null>(null);
  const [prediction, setPrediction] = useState<Prediction | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  // NEUE HILFSFUNKTION: Formatiert die Gesamtminuten in einen lesbaren String.
  const formatTravelTime = (totalMinutes: number): string => {
    if (totalMinutes < 0) {
      return "Ungültige Zeit";
    }

    // Wandle die Minuten in ganze Sekunden um, um Rundungsfehler zu vermeiden.
    const totalSeconds = Math.floor(totalMinutes * 60);
    
    const hours = Math.floor(totalSeconds / 3600);
    const remainingSecondsAfterHours = totalSeconds % 3600;
    const minutes = Math.floor(remainingSecondsAfterHours / 60);
    const seconds = remainingSecondsAfterHours % 60; // Der Rest sind die Sekunden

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
    <div className="container">
      <h2>Reisezeit-Vorhersage</h2>
      <p>Lade eine CSV-Datei mit den AES-Daaten hoch, um die voraussichtliche Reisezeit(ETT) zu berechnen.</p>

      <div {...getRootProps({ className: `dropzone ${isDragActive ? 'active' : ''} ${loading ? 'disabled' : ''}` })}>
        <input {...getInputProps()} />
        {loading ? <p>Verarbeite...</p> : <p>CSV-Datei hierher ziehen oder klicken, um sie auszuwählen</p>}
      </div>

      {file && !loading && <p className="file-info">Ausgewählte Datei: <strong>{file.name}</strong></p>}

      <button onClick={handleSubmit} disabled={loading || !file}>
        {loading ? 'Analysiere...' : 'Vorhersage starten'}
      </button>

      {loading && <div className="loader"></div>}
      {error && <div className="error-message">Fehler: {error}</div>}
      
      {prediction && (
        <div className="result-box">
          <h3>Ergebnis der Vorhersage:</h3>
          {/* KORREKTUR: Die neue Formatierungsfunktion wird hier aufgerufen. */}
          <p className="prediction">
            {formatTravelTime(prediction.estimated_travel_time)}
          </p>
        </div>
      )}
    </div>
  );
}

export default ETT;
