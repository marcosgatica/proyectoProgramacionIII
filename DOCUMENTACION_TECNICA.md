# Documentación Técnica - Sistema Hospitalario
Marcos Javier Gatica Paz / Carné: 6990-24-13700
Fatima del Rosario Pérez García / Carné: 6990-24-12755
Brenda Alejandra Molina Pantay / Carné: 6990-24-9225

Este documento detalla la arquitectura, el diseño de la base de datos, los endpoints de la API y la lógica interna de las estructuras de datos utilizadas en el Sistema de Gestión Hospitalaria.

---

## 1. Arquitectura del Sistema
El proyecto utiliza un modelo **Cliente-Servidor** estructurado en tres capas principales:

1. **Frontend (Capa de Presentación):** 
   - Construido con HTML5, CSS3 y JavaScript vanilla.
   - Utiliza la API `Fetch` nativa del navegador para comunicarse de forma asíncrona con el backend, permitiendo actualizar la interfaz sin recargar la página (SPA parcial).
2. **Backend (Capa de Negocio / Web Service):** 
   - Desarrollado en **Python 3** usando el framework **FastAPI**.
   - Actúa como intermediario entre la base de datos y el cliente. También se encarga de instanciar las **Estructuras de Datos Dinámicas** en memoria RAM para agilizar el procesamiento (Árboles y Listas).
3. **Base de Datos (Capa de Persistencia):**
   - Motor relacional **MySQL**.
   - Conectado al backend mediante la librería `mysql-connector-python`.

---

## 2. Esquema de Base de Datos (Inferencia)
El sistema requiere una base de datos llamada `citas_medicas_db` con las siguientes tablas principales:

### Tabla: `Pacientes`
| Columna | Tipo de Dato | Descripción |
| :--- | :--- | :--- |
| `id_paciente` | INT (PK, Auto Incremental) | Identificador único del paciente. |
| `nombre` | VARCHAR | Nombre completo del paciente. |
| `edad` | INT | Edad del paciente. |
| `nivel_urgencia` | INT | Nivel de triaje (1 = Más grave, 5 = Menos grave). |

### Tabla: `Medicos`
| Columna | Tipo de Dato | Descripción |
| :--- | :--- | :--- |
| `id_medico` | INT (PK, Auto Incremental) | Identificador único del médico. |
| `nombre` | VARCHAR | Nombre completo del médico. |
| `especialidad` | VARCHAR | Especialidad médica (ej. Pediatría, General). |

### Tabla: `Citas`
| Columna | Tipo de Dato | Descripción |
| :--- | :--- | :--- |
| `id_cita` | INT (PK, Auto Incremental) | Identificador único de la cita. |
| `id_paciente` | INT (FK) | Relación con la tabla `Pacientes`. |
| `id_medico` | INT (FK) | Relación con la tabla `Medicos`. |
| `fecha` | DATE | Fecha programada para la cita. |
| `hora` | TIME | Hora programada para la cita. |

---

## 3. Endpoints del Web Service (API RESTful)
La API está documentada automáticamente por FastAPI y accesible en `http://localhost:8000/docs`.

### Módulo de Urgencias
*   **`GET /urgencias`**
    *   **Propósito:** Retornar la lista de pacientes en la sala de espera de urgencias ordenados por prioridad vital.
    *   **Flujo interno:** Lee la tabla `Pacientes`, inserta los registros en un **Árbol Binario de Búsqueda** según el nivel de urgencia y extrae el listado con un recorrido *In-Orden*.
*   **`POST /urgencias`**
    *   **Propósito:** Registrar un nuevo paciente que llega a urgencias.
    *   **Body (JSON):** `{"nombre": "String", "edad": Int, "nivel_urgencia": Int}`

### Módulo de Citas Médicas
*   **`GET /agenda/{id_medico}`**
    *   **Propósito:** Obtener la agenda de trabajo diaria de un médico específico.
    *   **Flujo interno:** Realiza un `JOIN` entre `Citas` y `Pacientes`, ordenando por fecha y hora (ASC). Luego, inserta estos datos en una **Lista Enlazada Simple** para manejar la cola de atención.
*   **`POST /citas`**
    *   **Propósito:** Agendar una nueva cita médica.
    *   **Body (JSON):** `{"id_paciente": Int, "id_medico": Int, "fecha": "YYYY-MM-DD", "hora": "HH:MM"}`
*   **`DELETE /agenda/{id_medico}/atender`**
    *   **Propósito:** Simular la atención del siguiente paciente en la fila, removiéndolo de la agenda física (Lista Enlazada) y borrándolo de la Base de Datos.

### Módulo de Datos Auxiliares
*   **`GET /medicos`**: Retorna el catálogo de médicos registrados.
*   **`GET /pacientes`**: Retorna el listado de pacientes para los menús desplegables.

---

## 4. Implementación de Estructuras de Datos

El sistema hace un uso extensivo de la Programación Orientada a Objetos (POO) para crear estructuras de datos personalizadas en el archivo `estructuras.py`.

### 4.1. Árbol Binario de Búsqueda (`ArbolUrgencias`)
*   **Clase Nodo (`NodoArbol`):** Almacena el `id_paciente`, `nombre`, y `urgencia`. Posee punteros `izquierdo` y `derecho`.
*   **Lógica de Inserción:** 
    *   Las urgencias más graves (valores numéricos menores, ej. 1 o 2) se derivan hacia el subárbol **izquierdo**.
    *   Las urgencias menores (valores numéricos mayores, ej. 4 o 5) se derivan hacia el subárbol **derecho**.
*   **Extracción de Datos:** Se utiliza el algoritmo recursivo `_inorden(Izquierda -> Raíz -> Derecha)`. Esto garantiza que, sin importar el orden de llegada, el arreglo resultante siempre iniciará con los pacientes en estado crítico.

### 4.2. Lista Enlazada Simple (`ListaEnlazadaCitas`)
*   **Clase Nodo (`NodoCita`):** Almacena `id_cita`, `nombre_paciente`, `fecha` y `hora`. Posee un puntero `siguiente`.
*   **Lógica de Fila (Cola FIFO):** 
    *   La clase mantiene una referencia al primer paciente (`self.cabeza`).
    *   **Inserción:** El método `agregar_cita` recorre los punteros `siguiente` hasta encontrar el valor `None` (el final de la fila) para enlazar el nuevo paciente.
    *   **Extracción (Atención):** El método `extraer_siguiente()` toma el nodo en `self.cabeza`, guarda sus datos temporales, y redefine la nueva cabeza como `self.cabeza.siguiente`. Esta operación es **$O(1)$**, siendo inmensamente más eficiente que redimensionar un arreglo tradicional.

---

## 5. Medidas de Seguridad y Buenas Prácticas
- **Prevención SQL Injection:** Todas las consultas a MySQL utilizan el paso de parámetros seguros que provee `mysql-connector` (ej. `VALUES (%s, %s)`). Nunca se concatenan *strings* directamente en las sentencias SQL.
- **CORS (Cross-Origin Resource Sharing):** Configurado a través del middleware de FastAPI para permitir que los archivos HTML locales se comuniquen con el puerto del Web Service sin bloqueos del navegador.
- **Cierre de Conexiones:** Uso estricto de la estructura `try-except-finally` para asegurar que el `cursor.close()` y `conexion.close()` ocurran siempre, previniendo cuellos de botella en la Base de Datos.
