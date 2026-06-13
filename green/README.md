# Práctica: E-Commerce Hexagonal

## Descripción
Esta práctica utiliza arquitectura hexagonal y FastAPI para desarollar el backend
de un E-Commerce que cuenta con las siguientes funcionalidades:
- Gestión de usuarios (crear, listar)
- Gestión de productos (crear, listar)
- Gestión de ordenes (crear, listar)

## Tecnologías
- Python
- FastAPI
- MySQL
- SQLAlchemy
- JWT
- Passlib
- WebSockets
- HTML
- CSS
- JavaScript

## Estructura
El proyecto está estructurado de la siguiente manera:
- **domain**: Contiene los modelos y puertos del dominio
- **infrastructure**: Contiene la infraestructura de la aplicación
- **application**: Contiene los servicios de la aplicación
- **adapters**: Contiene los adaptadores de la aplicación

## Requisitos
(Ya previamente listados en requirements.txt)

- Python 3.9+
- FastAPI 0.136.1
- Pydantic 2.13.4
- SQLAlchemy 2.0.49

## Instalación
1. Descargar proyecto
2. Levantar servidor de MySQL
3. Crear base de datos "app" en MySQL
4. Instalar dependencias
5. Levantar servidor de FastAPI con uvicorn app.main:app --reload en el cmd en
la dirección del proyecto

## Notas
Se implementaron los siguientes cambios para esta práctica:
- Hasheo de contraseñas usando argon2
- Implementación de JWT
- Implementación de OAuth2.0

## Créditos
The one and only...

**Darío Jiménez Guzmán**
**23300739**
**6E1**

**Programación Web I - Prof. Octavio Villavicencio Cruz "Lord Kegovc"**