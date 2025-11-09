FROM node:20-alpine AS base
WORKDIR /app

ENV NODE_ENV=production \
    PORT=8080

COPY package.json package-lock.json* ./
RUN npm install --omit=dev && npm cache clean --force

COPY src ./src

EXPOSE 8080
CMD ["node", "src/index.js"]
