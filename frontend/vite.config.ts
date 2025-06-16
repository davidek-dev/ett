import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react-swc'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  // NEUER ABSCHNITT: Server-Konfiguration
  server: {
    // Diese Proxy-Konfiguration ist nur für den Entwicklungsmodus relevant.
    proxy: {
      // Wenn der Vite-Server eine Anfrage an '/api' erhält...
      '/api': {
        // KORREKTUR: Der Ziel-Host muss exakt mit dem Service-Namen
        // aus Ihrer compose.yaml übereinstimmen. In Ihrem Fall ist das 'backend'.
        target: 'http://ett-backend:8000',
        
        // Dies ist wichtig, damit der Host der Anfrage korrekt geändert wird.
        changeOrigin: true,
      }
    }
  }
})
