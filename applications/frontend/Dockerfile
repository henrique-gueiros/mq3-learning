# Tela do Sopro Seguro: o Node compila, o nginx serve o resultado e faz o proxy de /api e /mqtt.
FROM node:22 AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
# Vazias no Compose local (broker anônimo). No de produção, usuário só de leitura.
ARG VITE_MQTT_USUARIO=
ARG VITE_MQTT_SENHA=
ENV VITE_MQTT_USUARIO=$VITE_MQTT_USUARIO
ENV VITE_MQTT_SENHA=$VITE_MQTT_SENHA
RUN npm run build

FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80 443
