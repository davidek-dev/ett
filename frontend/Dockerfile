# Build context is the repository root (the Docs page embeds ../README.md).
FROM node:22-alpine AS deps
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund

FROM deps AS builder
COPY README.md /app/README.md
COPY frontend/ ./
RUN npm run build

FROM nginx:1.27-alpine-slim AS prod
COPY --from=builder /app/frontend/dist /usr/share/nginx/html
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
