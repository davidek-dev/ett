import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react-swc'
import tailwindcss from '@tailwindcss/vite'
import path from "path" 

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
  
  server: {
    // Add this port configuration to ensure Vite always uses 5173
    port: 5173,
    proxy: {
      '/api': {
        // This MUST target localhost where the backend container's port is exposed
        target: 'http://localhost:8000', 
        secure: false,
        ws: true,
        changeOrigin: true,
      }
    }
  }
})