import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react-swc'
import tailwindcss from '@tailwindcss/vite'
import path from "path" 

export default defineConfig({
  // "/" for a custom domain, "/ett/" for https://<user>.github.io/ett/
  base: process.env.VITE_BASE ?? "/",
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
    port: 5173,
    // The Docs page imports the repository README from the parent directory.
    fs: { allow: [".."] },
    proxy: {
      '/api': {
        target: 'http://localhost:8000', 
        secure: false,
        ws: true,
        changeOrigin: true,
      }
    }
  }
})