import mysql.connector
from mysql.connector import Error

def get_connection():
    """Establece la conexión con la base de datos de citas médicas en XAMPP."""
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',         
            password='',         
            database='citas_medicas_db',
            use_pure=True        # <--- ESTA ES LA LÍNEA QUE LO ARREGLA
        )
        
        if connection.is_connected():
            return connection

    except Error as e:
        print(f"Error al conectar a MySQL: {e}")
        return None

if __name__ == "__main__":
    prueba = get_connection()
    if prueba:
        print("✅ ¡Conexión exitosa a 'citas_medicas_db'!")
        prueba.close()