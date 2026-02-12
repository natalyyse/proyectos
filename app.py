from flask import Flask, request, send_file, jsonify
from PIL import Image
import io

app = Flask(__name__)

def comprimir_imagen(imagen_file, calidad=70):
    """
    Función auxiliar que recibe un archivo, lo comprime y devuelve 
    un objeto de bytes listo para enviar.
    """
    # 1. Abrimos la imagen con Pillow
    img = Image.open(imagen_file)
    
    # 2. Convertimos a RGB por si acaso envían un PNG con transparencia (RGBA)
    # JPEG no soporta transparencia.
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    
    # 3. Creamos un buffer de bytes en memoria (como un archivo virtual)
    img_io = io.BytesIO()
    
    # 4. Guardamos la imagen comprimida en ese buffer
    # 'optimize=True' hace una pasada extra para reducir tamaño sin bajar calidad visual
    # 'quality' ajusta la compresión JPEG (1-100)
    img.save(img_io, 'JPEG', quality=calidad, optimize=True)
    
    # 5. Rebobinamos el puntero del archivo al inicio para poder leerlo después
    img_io.seek(0)
    
    return img_io

@app.route('/compress', methods=['POST'])
def compress():
    # Validación básica: ¿Enviaron un archivo?
    if 'file' not in request.files:
        return jsonify({"error": "No se encontró el archivo 'file' en la petición"}), 400
    
    file = request.files['file']
    
    # Validación: ¿El archivo tiene nombre?
    if file.filename == '':
        return jsonify({"error": "Ningún archivo seleccionado"}), 400

    try:
        # Llamamos a nuestra lógica de negocio
        imagen_comprimida = comprimir_imagen(file)
        
        # Devolvemos la imagen directamente al navegador/cliente
        return send_file(
            imagen_comprimida, 
            mimetype='image/jpeg',
            as_attachment=True,
            download_name=f"compressed_{file.filename}"
        )
    except Exception as e:
        return jsonify({"error": f"Error procesando imagen: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)