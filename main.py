from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from config import get_connection
from estructuras.estructuras import ArbolUrgencias, ListaEnlazadaCitas
from pydantic import BaseModel

# 1. PRIMERO inicializamos la aplicación (Aquí nace 'app')
app = FastAPI(title="Sistema de Citas Médicas API")

# 2. SEGUNDO agregamos los permisos CORS para el Frontend HTML
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Modelo para recibir datos del frontend
class PacienteNuevo(BaseModel):
    nombre: str
    edad: int
    nivel_urgencia: int

class CitaNueva(BaseModel):
    id_paciente: int
    id_medico: int
    fecha: str
    hora: str

# 3. TERCERO definimos todas nuestras rutas
@app.get("/")
def inicio():
    return {"mensaje": "Bienvenido a la API del Hospital. Ve a /docs para ver los endpoints."}

@app.get("/urgencias")
def obtener_triaje():
    """Obtiene los pacientes de la BD y los ordena usando un Árbol Binario."""
    conexion = get_connection()
    if not conexion:
        raise HTTPException(status_code=500, detail="Sin conexión a la Base de Datos")

    try:
        cursor = conexion.cursor(dictionary=True)
        cursor.execute("SELECT id_paciente, nombre, nivel_urgencia FROM Pacientes")
        pacientes_db = cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener urgencias: {e}")
    finally:
        if 'cursor' in locals(): cursor.close()
        conexion.close()

    arbol = ArbolUrgencias()
    for p in pacientes_db:
        arbol.insertar(p['id_paciente'], p['nombre'], p['nivel_urgencia'])
    
    return {
        "origen_datos": "MySQL",
        "estructura_usada": "Árbol Binario de Búsqueda",
        "pacientes_ordenados": arbol.obtener_orden_urgencia()
    }

@app.post("/urgencias")
def registrar_paciente(paciente: PacienteNuevo):
    """Registra un nuevo paciente de urgencias en la Base de Datos."""
    conexion = get_connection()
    if not conexion:
        raise HTTPException(status_code=500, detail="Sin conexión a la BD")

    try:
        cursor = conexion.cursor()
        consulta = "INSERT INTO Pacientes (nombre, edad, nivel_urgencia) VALUES (%s, %s, %s)"
        cursor.execute(consulta, (paciente.nombre, paciente.edad, paciente.nivel_urgencia))
        conexion.commit()
        return {"mensaje": f"Paciente {paciente.nombre} registrado con éxito."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al registrar: {e}")
    finally:
        if 'cursor' in locals(): cursor.close()
        conexion.close()

@app.get("/agenda/{id_medico}")
def obtener_agenda_medico(id_medico: int):
    """Obtiene las citas de un médico y las encola en una Lista Enlazada."""
    conexion = get_connection()
    if not conexion:
        raise HTTPException(status_code=500, detail="Sin conexión a la Base de Datos")

    try:
        cursor = conexion.cursor(dictionary=True)
        consulta = """
            SELECT c.id_cita, p.nombre, c.fecha, c.hora 
            FROM Citas c
            JOIN Pacientes p ON c.id_paciente = p.id_paciente
            WHERE c.id_medico = %s
            ORDER BY c.fecha ASC, c.hora ASC
        """
        cursor.execute(consulta, (id_medico,))
        citas_db = cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener agenda: {e}")
    finally:
        if 'cursor' in locals(): cursor.close()
        conexion.close()

    agenda = ListaEnlazadaCitas()
    for cita in citas_db:
        hora_str = str(cita['hora'])
        fecha_str = str(cita.get('fecha', ''))
        agenda.agregar_cita(cita['id_cita'], cita['nombre'], hora_str, fecha_str)

    return {
        "medico_id": id_medico,
        "estructura_usada": "Lista Enlazada Simple",
        "agenda_del_dia": agenda.mostrar_citas()
    }

@app.get("/medicos")
def obtener_medicos():
    """Devuelve el listado de médicos registrados."""
    conexion = get_connection()
    if not conexion:
        raise HTTPException(status_code=500, detail="Sin conexión a la Base de Datos")
    try:
        cursor = conexion.cursor(dictionary=True)
        # Asumimos que tienes una tabla Medicos con id_medico, nombre y especialidad
        cursor.execute("SELECT id_medico, nombre, especialidad FROM Medicos")
        return cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener médicos: {e}")
    finally:
        if 'cursor' in locals(): cursor.close()
        conexion.close()

@app.get("/pacientes")
def obtener_pacientes():
    """Devuelve el listado de todos los pacientes para el selector de citas."""
    conexion = get_connection()
    if not conexion:
        raise HTTPException(status_code=500, detail="Sin conexión a la Base de Datos")
    try:
        cursor = conexion.cursor(dictionary=True)
        cursor.execute("SELECT id_paciente, nombre FROM Pacientes ORDER BY nombre ASC")
        return cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener pacientes: {e}")
    finally:
        if 'cursor' in locals(): cursor.close()
        conexion.close()

@app.post("/citas")
def registrar_cita(cita: CitaNueva):
    """Registra una nueva cita médica en la Base de Datos."""
    conexion = get_connection()
    if not conexion:
        raise HTTPException(status_code=500, detail="Sin conexión a la BD")

    try:
        cursor = conexion.cursor()
        consulta = "INSERT INTO Citas (id_paciente, id_medico, fecha, hora) VALUES (%s, %s, %s, %s)"
        cursor.execute(consulta, (cita.id_paciente, cita.id_medico, cita.fecha, cita.hora))
        conexion.commit()
        return {"mensaje": "Cita registrada con éxito."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al registrar cita: {e}")
    finally:
        if 'cursor' in locals(): cursor.close()
        conexion.close()

@app.delete("/agenda/{id_medico}/atender")
def atender_siguiente_cita(id_medico: int):
    """Obtiene la agenda, usa la Lista Enlazada para sacar al primero y lo borra de la BD."""
    conexion = get_connection()
    if not conexion:
        raise HTTPException(status_code=500, detail="Sin conexión a la Base de Datos")

    try:
        cursor = conexion.cursor(dictionary=True)
        consulta = """
            SELECT c.id_cita, p.nombre, c.fecha, c.hora 
            FROM Citas c
            JOIN Pacientes p ON c.id_paciente = p.id_paciente
            WHERE c.id_medico = %s
            ORDER BY c.fecha ASC, c.hora ASC
        """
        cursor.execute(consulta, (id_medico,))
        citas_db = cursor.fetchall()
        
        agenda = ListaEnlazadaCitas()
        for cita in citas_db:
            agenda.agregar_cita(cita['id_cita'], cita['nombre'], str(cita['hora']), str(cita.get('fecha', '')))
        
        siguiente = agenda.extraer_siguiente()
        if siguiente is None:
            return {"mensaje": "No hay pacientes en espera para este médico."}
        
        cursor.execute("DELETE FROM Citas WHERE id_cita = %s", (siguiente.id_cita,))
        conexion.commit()
        return {"mensaje": f"Paciente {siguiente.nombre_paciente} atendido con éxito."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al atender cita: {e}")
    finally:
        if 'cursor' in locals(): cursor.close()
        conexion.close()