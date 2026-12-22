FROM node:22-bookworm-slim
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1 API_URL=http://api:8000
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build
USER node
CMD ["npm","start"]
