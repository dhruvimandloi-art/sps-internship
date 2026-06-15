# Stage 1: Build React App
FROM node:20-alpine AS build

WORKDIR /app

# Copy package config files
COPY package*.json ./
RUN npm ci

# Copy all files
COPY . .

# Set Vite API URL to use the relative proxy path
ENV VITE_API_URL=/api
RUN npm run build

# Stage 2: Serve React App with Nginx
FROM nginx:alpine

# Copy custom Nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copy build files from build stage
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
