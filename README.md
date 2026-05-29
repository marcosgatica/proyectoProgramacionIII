# Sistema de Gestión Hospitalaria (Triaje y Citas)

Este proyecto es un sistema integral para la gestión de pacientes en un entorno hospitalario. Se divide en dos módulos principales: **Sala de Urgencias (Triaje)** y **Gestión de Citas Médicas**. 

El sistema destaca por combinar la persistencia de datos tradicional (Base de Datos Relacional) con el uso de **Estructuras de Datos Dinámicas en Memoria** para procesar la lógica de negocio de manera eficiente.



## Tecnologías Utilizadas
- **Backend:** Python con FastAPI (Web Service RESTful).
- **Base de Datos:** MySQL (`citas_medicas_db`) con `mysql-connector-python`.
- **Frontend:** HTML5, CSS3 y JavaScript puro (Fetch API).
- **Estructuras de Datos (Python puro):** Nodos, Árbol Binario de Búsqueda y Lista Enlazada Simple.



## Justificación de Estructuras de Datos (Lógica de Negocio)
Una de las características principales de este sistema es que extrae los datos desde MySQL y los estructura en la memoria RAM del servidor para su procesamiento eficiente:

### 1. Árbol Binario de Búsqueda (Módulo de Urgencias)
- **Uso:** Organizar la fila de espera de urgencias.
- **Justificación:** En urgencias, el orden de atención **no es por llegada (FIFO)**, sino por **prioridad vital** (Nivel 1 al 5). Se utilizó un Árbol Binario de Búsqueda donde las inserciones a la *izquierda* representan mayor gravedad y a la *derecha* menor gravedad. 
- **Ventaja:** Al realizar un recorrido **In-Orden** (Izquierda -> Raíz -> Derecha), el sistema devuelve instantáneamente la lista de pacientes perfectamente ordenada del más grave al menos grave.

### 2. Lista Enlazada Simple (Módulo de Citas Médicas)
- **Uso:** Gestionar la agenda del día de cada médico.
- **Justificación:** Las citas médicas funcionan bajo un modelo de **Cola (Queue / FIFO)**. El primer paciente agendado es el primero en ser atendido. La Lista Enlazada permite agregar citas al final de la jornada (`actual.siguiente`) y extraer al paciente actual desde el inicio (`cabeza`) con una complejidad de tiempo **O(1)**.
- **Ventaja:** Permite simular el flujo real de un consultorio (llamar al siguiente paciente y retirarlo de la fila de espera) de forma mucho más natural y óptima que utilizando listas nativas (`arrays`).

## ⚙️ Instrucciones de Ejecución

1. **Base de Datos:**
   - Inicia los servicios de Apache y MySQL (ej. usando XAMPP).
   - Asegúrate de tener la base de datos `citas_medicas_db` creada con las tablas `Pacientes`, `Medicos` y `Citas`.

2. **Backend (API):**
   - Abre una terminal en la carpeta raíz del proyecto.
   - Ejecuta el servidor de FastAPI con Uvicorn:
     ```bash
     uvicorn main:app --reload
     ```
   - La API estará disponible en `http://localhost:8000`. Puedes consultar la documentación automática en `http://localhost:8000/docs`.

3. **Frontend:**
   - Simplemente abre los archivos `dashboard.html` o `citas.html` (ubicados en la carpeta `frontend/`) en tu navegador web de preferencia. No requiere servidor adicional para el frontend.