class NodoCita:
    """Representa a un paciente individual esperando su cita."""
    def __init__(self, id_cita, nombre_paciente, hora, fecha=""):
        self.id_cita = id_cita
        self.nombre_paciente = nombre_paciente
        self.fecha = fecha
        self.hora = hora
        self.siguiente = None  # Puntero hacia el siguiente paciente en la fila

class ListaEnlazadaCitas:
    """Gestiona la agenda del día para un médico específico."""
    def __init__(self):
        self.cabeza = None  # El primer paciente en la fila

    def agregar_cita(self, id_cita, nombre_paciente, hora, fecha=""):
        """Añade un nuevo paciente al final de la jornada."""
        nuevo_nodo = NodoCita(id_cita, nombre_paciente, hora, fecha)
        
        # Si la lista está vacía, este es el primer paciente
        if self.cabeza is None:
            self.cabeza = nuevo_nodo
        else:
            # Recorremos la lista hasta llegar al final
            actual = self.cabeza
            while actual.siguiente:
                actual = actual.siguiente
            # Enlazamos al nuevo paciente al final de la fila
            actual.siguiente = nuevo_nodo

    def mostrar_citas(self):
        """Devuelve una representación en texto de la fila de espera."""
        citas = []
        actual = self.cabeza
        while actual:
            if actual.fecha:
                citas.append(f"[{actual.fecha} | {actual.hora}] {actual.nombre_paciente}")
            else:
                citas.append(f"[{actual.hora}] {actual.nombre_paciente}")
            actual = actual.siguiente
        return citas
        
    def atender_siguiente(self):
        """Simula la entrada del paciente al consultorio, sacándolo de la lista."""
        if self.cabeza is None:
            return "No hay pacientes en espera."
        
        atendido = self.cabeza
        # Desplazamos la cabeza al siguiente paciente
        self.cabeza = self.cabeza.siguiente
        return f"Atendiendo a: {atendido.nombre_paciente}"

    def extraer_siguiente(self):
        """Extrae el paciente de la lista y devuelve su nodo completo (útil para saber su ID en BD)."""
        if self.cabeza is None:
            return None
        atendido = self.cabeza
        self.cabeza = self.cabeza.siguiente
        return atendido

# ==========================================
# Zona de pruebas (Solo se ejecuta si corres este archivo directamente)
# ==========================================
if __name__ == "__main__":
    agenda_dr_gomez = ListaEnlazadaCitas()
    
    # Simulamos agregar pacientes
    agenda_dr_gomez.agregar_cita(1, "Carlos Ruiz", "09:00")
    agenda_dr_gomez.agregar_cita(2, "Ana López", "09:30")
    
    print("Agenda inicial:")
    print(agenda_dr_gomez.mostrar_citas())
    
    print("\nLlamando al consultorio:")
    print(agenda_dr_gomez.atender_siguiente())
    
    print("\nAgenda restante:")
    print(agenda_dr_gomez.mostrar_citas())

    #Búsqueda de árbol binario, se realiza la prioridad por el nivel de urgencia (1, 2, 3, 4 y 5)

class NodoArbol:
    """Representa a un paciente dentro del sistema de triaje (urgencias)."""
    
    def __init__(self, id_paciente, nombre, urgencia):
        self.id_paciente = id_paciente
        self.nombre = nombre
        self.urgencia = urgencia
        self.izquierdo = None  # Apuntará a pacientes MÁS graves (ej. 1 o 2)
        self.derecho = None    # Apuntará a pacientes MENOS graves (ej. 4 o 5)

class ArbolUrgencias:
    """Organiza a los pacientes del hospital según su prioridad de atención."""
    def __init__(self):
        self.raiz = None

    def insertar(self, id_paciente, nombre, urgencia):
        """Punto de entrada para agregar un nuevo paciente al árbol."""
        if self.raiz is None:
            self.raiz = NodoArbol(id_paciente, nombre, urgencia)
        else:
            self._insertar_recursivo(self.raiz, id_paciente, nombre, urgencia)

    def _insertar_recursivo(self, nodo_actual, id_paciente, nombre, urgencia):
        """Lógica interna para acomodar al paciente en la rama correcta."""
        # Si la urgencia es MENOR (es decir, más grave), va a la IZQUIERDA
        if urgencia < nodo_actual.urgencia:
            if nodo_actual.izquierdo is None:
                nodo_actual.izquierdo = NodoArbol(id_paciente, nombre, urgencia)
            else:
                self._insertar_recursivo(nodo_actual.izquierdo, id_paciente, nombre, urgencia)
        
        # Si la urgencia es MAYOR o igual (es decir, menos grave), va a la DERECHA
        else:
            if nodo_actual.derecho is None:
                nodo_actual.derecho = NodoArbol(id_paciente, nombre, urgencia)
            else:
                self._insertar_recursivo(nodo_actual.derecho, id_paciente, nombre, urgencia)

    def obtener_orden_urgencia(self):
        """Extrae la lista de pacientes ordenados del más grave al menos grave."""
        pacientes_ordenados = []
        self._inorden(self.raiz, pacientes_ordenados)
        return pacientes_ordenados

    def _inorden(self, nodo_actual, lista):
        """Recorrido In-Orden: Izquierda -> Raíz -> Derecha"""
        if nodo_actual is not None:
            self._inorden(nodo_actual.izquierdo, lista) # Busca los más graves primero
            lista.append(f"[Nivel {nodo_actual.urgencia}] {nodo_actual.nombre}")
            self._inorden(nodo_actual.derecho, lista)   # Luego busca los menos graves

    def atender_mas_urgente(self):
        """Busca, atiende y elimina al paciente con mayor prioridad (más a la izquierda)."""
        if self.raiz is None:
            return "No hay pacientes en urgencias."

        # Caso especial: la raíz es el paciente más grave (no hay nadie a su izquierda)
        if self.raiz.izquierdo is None:
            atendido = self.raiz
            self.raiz = self.raiz.derecho # El nuevo inicio es el hijo derecho
            return f"Atendiendo urgencia: {atendido.nombre} (Nivel {atendido.urgencia})"

        # Buscar el nodo más a la izquierda (el más grave)
        padre = self.raiz
        actual = self.raiz.izquierdo
        while actual.izquierdo is not None:
            padre = actual
            actual = actual.izquierdo

        atendido = actual
        padre.izquierdo = actual.derecho  # Lo quitamos enlazando al padre con el hijo derecho del nodo
        return f"Atendiendo urgencia: {atendido.nombre} (Nivel {atendido.urgencia})"

# ==========================================
# Actualiza tu zona de pruebas al final del archivo con esto:
# ==========================================
if __name__ == "__main__":
    print("--- PRUEBA DE ÁRBOL DE URGENCIAS ---")
    triaje = ArbolUrgencias()
    
    # Llegan pacientes en desorden a la sala de emergencias
    triaje.insertar(1, "Juan (Chequeo)", 5)
    triaje.insertar(2, "María (Infarto)", 1)
    triaje.insertar(3, "Carlos (Dolor leve)", 3)
    triaje.insertar(4, "Lucía (Hueso roto)", 2)
    
    print("Pacientes ordenados automáticamente por el Árbol (In-Orden):")
    for paciente in triaje.obtener_orden_urgencia():
        print(paciente)

    print("\n--- LLAMANDO AL MÉDICO ---")
    print(triaje.atender_mas_urgente()) # Debería atender a María (Nivel 1)
    
    print("\nPacientes restantes en la sala:")
    for paciente in triaje.obtener_orden_urgencia():
        print(paciente)