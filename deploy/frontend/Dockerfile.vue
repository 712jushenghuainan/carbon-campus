FROM node:22-alpine AS build
WORKDIR /frontend
ARG FRONTEND_SOURCE=.e2e-frontend/frontend
COPY ${FRONTEND_SOURCE}/package*.json ./
RUN npm ci
COPY ${FRONTEND_SOURCE}/ ./
ARG VITE_API_BASE_URL=/api/v1
ENV VITE_API_BASE_URL=${VITE_API_BASE_URL}
RUN npm run build

FROM nginx:1.27-alpine
COPY deploy/frontend/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /frontend/dist/ /usr/share/nginx/html/
EXPOSE 80
