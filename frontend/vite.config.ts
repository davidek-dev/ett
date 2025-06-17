import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react-swc'
import tailwindcss from '@tailwindcss/vite'
import path from "path"


// https://vitejs.dev/config/
export default defineConfig({
  plugins: 
  [
    react(),
    tailwindcss()
  ],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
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
