# 🍲 Plataforma de Recetas - Sistemas Distribuidos (DS)

Este proyecto es una aplicación cliente-servidor desarrollada para la materia de **Sistemas Distribuidos**. Consiste en una plataforma interactiva de gestión de recetas que integra un sistema distribuido para el análisis de sentimiento de las reseñas de los usuarios, separando las cargas de trabajo entre servicios locales y en la nube.

La arquitectura se compone de múltiples nodos que se comunican mediante APIs REST, garantizando el desacoplamiento de los servicios y la escalabilidad del sistema.

### ⚙️ Arquitectura y Componentes
* **Cliente (Frontend Kivy):** Interfaz gráfica de escritorio concurrente (usando hilos) que consume el API Gateway sin bloquear la interfaz.
* **API Gateway (Flask):** Servidor central que orquesta las operaciones CRUD sobre la base de datos y enruta las peticiones de análisis a los microservicios correspondientes.
* **Microservicio Local:** Nodo Flask independiente (puerto 5001) que ejecuta un algoritmo de análisis de sentimiento local basado en diccionarios.
* **Procesamiento Cloud (Google Gemini):** Nodo remoto en la nube que aplica Inteligencia Artificial generativa para extraer métricas de satisfacción contextuales.
* **Base de Datos (MongoDB):** Persistencia de documentos NoSQL.

### 🛠️ Tecnologías
* Python 3
* Flask & Flask-CORS
* Kivy (GUI)
* MongoDB (PyMongo)
* Google Generative AI (Gemini 2.5 Flash API)

### 🚀 Cómo ejecutar
1. Inicia el servidor MongoDB.
2. Ejecuta el archivo `run_all.bat` para levantar la API Gateway, el Microservicio de Sentimientos y el Cliente Kivy.
