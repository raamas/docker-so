# Entorno Docker: Nginx, Node.js, PostgreSQL, pgAdmin, Jupyter y Monitor
 
Entorno de desarrollo multi-contenedor desplegado con **Docker Compose**. Cada servicio corre en su propio contenedor y todos se comunican a través de una red interna.
 
## Tabla de contenido
 
1. [Descripción del proyecto](#1-descripción-del-proyecto)
2. [Arquitectura del entorno](#2-arquitectura-del-entorno)
3. [Requisitos previos](#3-requisitos-previos)
4. [Pasos de instalación](#4-pasos-de-instalación)
5. [Capturas de pantalla](#5-capturas-de-pantalla)
6. [Comandos utilizados](#6-comandos-utilizados)
7. [Solución de problemas](#7-solución-de-problemas)
8. [Integrantes](#8-integrantes)
---
 
## 1. Descripción del proyecto
 
Este proyecto levanta un entorno completo con un solo comando (`docker compose up`). Incluye:
 
| Servicio | Tecnología | Función |
|---|---|---|
| `web` | Nginx | Servidor web. Publica la página del grupo y actúa como proxy hacia la API. |
| `api` | Node.js + Express | API REST que consulta la base de datos. |
| `db` | PostgreSQL 16 | Base de datos con persistencia en un volumen. |
| `pgadmin` | pgAdmin 4 | Interfaz web para administrar PostgreSQL. |
| `jupyter` | Jupyter Lab | Entorno de notebooks para análisis de datos. |
| `monitor` | Python + Flask + psutil | Aplicación web que muestra CPU, RAM, disco y procesos. |
 
> **Nota sobre el monitor:** los contenedores comparten el kernel del host. Con Docker Desktop en Windows, la aplicación muestra los recursos de la máquina virtual de WSL2, no los de Windows directamente.
 
### Estructura del repositorio
 
```
entorno-docker/
├── docker-compose.yml
├── .env.example
├── .gitignore
├── README.md
├── nginx/
│   ├── default.conf
│   └── html/index.html
├── node-api/
│   ├── Dockerfile
│   ├── package.json
│   └── server.js
├── monitor/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app.py
│   └── templates/index.html
├── db/
│   └── init.sql
├── notebooks/
└── docs/
    ├── guia.md
    └── capturas/
```
 
---
 
## 2. Arquitectura del entorno
 
Todos los contenedores pertenecen a la red `appnet` (tipo bridge). Dentro de esa red, cada servicio se encuentra por su **nombre de servicio** (por ejemplo `db`, `api`).
 
```
                      Navegador (host)
   :8080        :3000       :5050       :8888       :5000
     │            │           │           │           │
┌────┴───────────┴───────────┴───────────┴───────────┴────────┐
│                     red Docker: appnet                      │
│                                                             │
│  ┌───────┐     ┌───────┐     ┌──────────┐                   │
│  │  web  │────▶│  api  │────▶│    db    │◀──── pgadmin      │
│  │ Nginx │     │ Node  │     │ Postgres │                   │
│  └───────┘     └───────┘     └────┬─────┘                   │
│                                   │                         │
│  ┌─────────┐   ┌─────────┐   volumen pgdata                 │
│  │ jupyter │   │ monitor │                                  │
│  └─────────┘   └─────────┘                                  │
└─────────────────────────────────────────────────────────────┘
```
 
### Servicios, contenedores y puertos
 
| Servicio | Contenedor | Imagen | Puerto host → contenedor |
|---|---|---|---|
| `web` | `web_nginx` | `nginx:alpine` | 8080 → 80 |
| `api` | `node_api` | build `./node-api` (`node:20-alpine`) | 3000 → 3000 |
| `db` | `pg_db` | `postgres:16` | (solo red interna) |
| `pgadmin` | `pgadmin` | `dpage/pgadmin4` | 5050 → 80 |
| `jupyter` | `jupyter` | `quay.io/jupyter/scipy-notebook` | 8888 → 8888 |
| `monitor` | `monitor` | build `./monitor` (`python:3.12-slim`) | 5000 → 5000 |
 
### Volúmenes
 
| Volumen | Uso |
|---|---|
| `pgdata` | Datos de PostgreSQL. |
| `pgadmin_data` | Configuración y servidores guardados de pgAdmin. |
| `./notebooks` (bind mount) | Notebooks de Jupyter, visibles en el repositorio. |
 
### Flujo de una petición a la API
 
`Navegador → Nginx (8080) → /api/ → Node.js (3000) → PostgreSQL (5432)`
 
---
 
## 3. Requisitos previos
 
- **Windows 10/11** con **WSL2** y una distribución **Ubuntu**.
- **Docker Engine** y el plugin **Docker Compose** instalados dentro de Ubuntu (ver [3.1](#31-instalar-docker-engine-en-ubuntu-wsl)). Alternativa: Docker Desktop con la integración WSL activada (*Settings → Resources → WSL Integration → activar Ubuntu*).
- **Git**.
- Puertos libres en el equipo: `8080`, `3000`, `5050`, `8888`, `5000`.
### 3.1. Instalar Docker Engine en Ubuntu (WSL)
 
Si ya tienes Docker, salta a la verificación.
 
```bash
# Terminal gráfica (opcional)
sudo apt update
sudo apt install gnome-terminal
 
# Repositorio oficial de Docker
sudo apt update
sudo apt install ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
 
sudo tee /etc/apt/sources.list.d/docker.sources <<EOF
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF
 
# Instalación de Docker
sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```
 
> Si Docker no está en ejecución, inícialo con `sudo service docker start`. Si tu usuario no pertenece al grupo `docker`, antepón `sudo` a los comandos `docker`.
 
### 3.2. Verificación (en la terminal de Ubuntu)
 
```bash
docker --version
docker compose version
git --version
docker run hello-world
```
 
> **Recomendación:** clona y trabaja dentro del sistema de archivos de Linux (`~/`), no en `/mnt/c/...`. Es mucho más rápido y evita problemas de permisos.
 
---
 
## 4. Pasos de instalación
 
### 4.1. Clonar el repositorio
 
```bash
git clone https://github.com/raamas/docker-so
cd entorno-docker
```
 
### 4.2. Configurar las variables de entorno
 
```bash
cp .env.example .env
```
 
Edita `.env` si quieres cambiar las credenciales. Valores de ejemplo:
 
```env
POSTGRES_USER=admin
POSTGRES_PASSWORD=clave_segura_123
POSTGRES_DB=univalle_db
PGADMIN_EMAIL=admin@admin.com
PGADMIN_PASSWORD=admin123
JUPYTER_TOKEN=univalle2026
```
 
> `.env` está en `.gitignore` y no se sube al repositorio. El correo de pgAdmin debe tener un dominio válido (por ejemplo `.com`; `.local` no es aceptado).
 
### 4.3. Construir y levantar el entorno
 
```bash
docker compose up -d --build
```
 
### 4.4. Verificar que todo está corriendo
 
```bash
docker ps
docker compose ps
```
 
Deben aparecer 6 contenedores: `web_nginx`, `node_api`, `pg_db`, `pgadmin`, `jupyter` y `monitor`.
 
### 4.5. Acceder a los servicios
 
| Servicio | URL |
|---|---|
| Página del grupo | http://localhost:8080 |
| API (vía Nginx) | http://localhost:8080/api/integrantes |
| API (directa) | http://localhost:3000 |
| Monitor de recursos | http://localhost:5000 |
| pgAdmin | http://localhost:5050 |
| Jupyter Lab | http://localhost:8888 (token = `JUPYTER_TOKEN` del `.env`) |
 
### 4.6. Conectar pgAdmin a PostgreSQL
 
1. Entra a http://localhost:5050 con `PGADMIN_EMAIL` y `PGADMIN_PASSWORD`.
2. Clic derecho en **Servers → Register → Server**.
3. Pestaña **General**: en *Name* escribe cualquier etiqueta (por ejemplo `Postgres Univalle`).
4. Pestaña **Connection**:
| Campo | Valor |
|---|---|
| Host name/address | `db` (nombre del servicio, **no** `localhost`) |
| Port | `5432` |
| Maintenance database | `univalle_db` (valor de `POSTGRES_DB`) |
| Username | valor de `POSTGRES_USER` |
| Password | valor de `POSTGRES_PASSWORD` |
 
### 4.7. Probar la conexión desde Jupyter
 
Crea un notebook en la carpeta `work/` y ejecuta:
 
```python
!pip install psycopg2-binary -q
import psycopg2
conn = psycopg2.connect(host="db", dbname="univalle_db", user="admin", password="clave_segura_123")
cur = conn.cursor()
cur.execute("SELECT * FROM integrantes")
print(cur.fetchall())
```
 
### 4.8. Detener el entorno
 
```bash
docker compose down        # detiene y elimina contenedores; conserva los datos
docker compose down -v     # además elimina los volúmenes (borra los datos)
```
 
---
 
## 5. Capturas de pantalla
 
> Guarda tus capturas en `docs/capturas/` con estos nombres (o ajusta las rutas).
 
### Versiones de Docker, Compose y Git
![Versiones](docs/capturas/01-versiones.png)
 
### Contenedores en ejecución (`docker ps`)
![docker ps](docs/capturas/02-docker-ps.png)
 
### Página del grupo (Nginx)
![Página del grupo](docs/capturas/03-pagina-grupo.png)
 
### Respuesta de la API (`/api/integrantes`)
![API](docs/capturas/04-api-integrantes.png)
 
### Monitor de recursos
![Monitor](docs/capturas/05-monitor.png)
 
### pgAdmin conectado a PostgreSQL
![pgAdmin](docs/capturas/06-pgadmin.png)
 
### Jupyter Lab con el notebook ejecutado
![Jupyter](docs/capturas/07-jupyter.png)

### Aislamiento de servicios (`docker top` y `docker network inspect`)
![Aislamiento](docs/capturas/08-aislamiento.png)
![Red appnet](docs/capturas/08b-red.png)

### Persistencia de datos (`down` seguido de `up`)
![Persistencia](docs/capturas/09-persistencia.png)
![Datos después del reinicio](docs/capturas/09b-persistencia-despues.png)
 
## 6. Comandos utilizados
 
### Instalación de Docker Engine en Ubuntu
 
```bash
sudo apt update
sudo apt install gnome-terminal
sudo apt update
sudo apt install ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
sudo tee /etc/apt/sources.list.d/docker.sources <<EOF
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF
sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```
 
### Verificación del entorno
 
```bash
docker --version
docker compose version
git --version
docker run hello-world
```
 
### Creación de la estructura del proyecto
 
```bash
mkdir -p ~/entorno-docker/{nginx/html,node-api,monitor/templates,db,notebooks,docs/capturas}
cd ~/entorno-docker
touch docker-compose.yml .env .env.example .gitignore README.md
```
 
### Ciclo de vida con Docker Compose
 
```bash
docker compose up -d --build     # construir y levantar en segundo plano
docker compose ps                # estado de los servicios
docker compose config            # validar y mostrar la configuración
docker compose config --services # listar los servicios definidos
docker compose logs -f api       # seguir los logs de un servicio (con sudo si no estás en el grupo docker)
docker compose restart api       # reiniciar un servicio
docker compose down              # detener y eliminar contenedores
docker compose down -v           # ... y eliminar volúmenes
```
 
### Inspección de contenedores
 
```bash
docker ps
docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Ports}}\t{{.Status}}"
docker logs node_api
docker top pg_db
docker top web_nginx
docker top node_api
docker exec -it web_nginx ps aux
```
 
### Base de datos
 
```bash
docker exec -it pg_db psql -U admin -d univalle_db
```
 
### Redes y volúmenes
 
```bash
docker network ls
docker network inspect entorno-docker_appnet
docker volume ls
docker exec -it web_nginx ping -c 2 api    # conectividad entre servicios
docker exec -it pgadmin ping -c 2 db
```
 
### Comprobar que cada servicio está en su propio contenedor
 
```bash
docker exec -it node_api which psql       
docker exec -it pg_db which node          
docker exec -it web_nginx which python    
```
 
### Git y GitHub
 
```bash
git config --global user.name "Tu Nombre"
git config --global user.email "tucorreo@correo.com"
git init
git add .
git commit -m "Entorno Docker: Nginx, Node, PostgreSQL, pgAdmin, Jupyter y monitor"
git branch -M main
git remote add origin git@github.com:TU_USUARIO/entorno-docker.git
git push -u origin main
```
 
---
 
## 7. Solución de problemas
 
| Problema | Causa y solución |
|---|---|
| `port is already allocated` | Otro programa usa ese puerto. Cambia el número de la izquierda en el compose, por ejemplo `"8081:80"`. |
| `empty compose file` | `docker-compose.yml` está vacío, sin guardar o en otra carpeta. Revisa con `pwd`, `ls -la` y `wc -c docker-compose.yml`. |
| pgAdmin no arranca | El correo de `.env` debe tener un dominio válido (no `.local`). |
| La API no conecta a Postgres | Usa `DB_HOST=db`, no `localhost`. Si cambiaste usuario o clave tras el primer arranque, ejecuta `docker compose down -v` y vuelve a levantar. |
| `password authentication failed` | Postgres conserva la clave anterior en el volumen. Recrea con `docker compose down -v`. |
| Jupyter pide token | Es el valor de `JUPYTER_TOKEN` en `.env`. |
| `docker` no se reconoce en Ubuntu | Activa tu distro en Docker Desktop → *Settings → Resources → WSL Integration*. |
| `git push` pide usuario y contraseña | El remoto es HTTPS. Cámbialo a SSH: `git remote set-url origin git@github.com:TU_USUARIO/entorno-docker.git`, o usa un Personal Access Token en lugar de la contraseña. |
 
---
 
## 8. Integrantes
 
| Nombre | Código |
|---|---|---|
| Juan Stevan Cataño Hernandez | 25599832 | 
| Manuel Alejandro Ortiz Zabala  | 2559767 | 
| omar denilson riascos cordoba | 2559990 | 

 
**Curso:** Sistemas Operaativos
**Docente:** Julian Castro
**Universidad del Valle, 2026**