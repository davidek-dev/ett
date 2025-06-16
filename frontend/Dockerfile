# frontend/Dockerfile

# ===== STUFE 1: Abhängigkeiten (Basis für beide Modi) =====
FROM node:18-alpine AS deps
WORKDIR /app
COPY package*.json ./
RUN npm install

# ===== STUFE 2: Entwicklungs-Stufe =====
FROM deps AS dev
WORKDIR /app
# Kopiere die bereits installierten node_modules aus der ersten Stufe
COPY --from=deps /app/node_modules ./node_modules
# Kopiere den gesamten Quellcode. Dieser wird durch das Volume überschrieben,
# dient aber als Fallback.
COPY . .
EXPOSE 5173
# Der Standard-Befehl für diese Stufe
CMD ["npm", "run", "dev"]

# ===== STUFE 3: Produktions-Build-Stufe =====
FROM deps AS builder
WORKDIR /app
COPY . .
RUN npm run build

# ===== STUFE 4: Produktions-Laufzeit-Stufe =====
FROM nginx:1.27-alpine-slim AS prod
# Kopiere nur die gebauten, statischen Dateien aus der Builder-Stufe
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
# Der Standard-Befehl für diese Stufe
CMD ["nginx", "-g", "daemon off;"]
