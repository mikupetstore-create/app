import os
from flask import Flask, request, render_template, send_from_directory
from google.cloud import vision
from dotenv import load_dotenv

# Cargar las variables de entorno (p. ej., GOOGLE_APPLICATION_CREDENTIALS)
load_dotenv()

app = Flask(__name__)

# Configuración
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Instanciar el cliente de Google Cloud Vision
vision_client = vision.ImageAnnotatorClient()

@app.route('/', methods=['GET', 'POST'])
def upload_and_analyze():
    if request.method == 'POST':
        # Verificar si se subió un archivo
        if 'file' not in request.files:
            return render_template('index.html', error='No se seleccionó ningún archivo.')
        
        file = request.files['file']
        if file.filename == '':
            return render_template('index.html', error='No se seleccionó ningún archivo.')

        if file:
            # Guardar el archivo subido
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(filepath)

            # Leer el contenido de la imagen
            with open(filepath, 'rb') as image_file:
                content = image_file.read()

            # Preparar la imagen para la API de Vision
            image = vision.Image(content=content)

            # Realizar la detección de etiquetas (labels)
            response = vision_client.label_detection(image=image)
            labels = response.label_annotations

            # Realizar la detección de objetos
            objects = vision_client.object_localization(image=image).localized_object_annotations

            # Renderizar la plantilla con los resultados
            return render_template('index.html', 
                                   labels=labels, 
                                   objects=objects, 
                                   image_filename=file.filename)

    # Para peticiones GET, solo mostrar la página de subida
    return render_template('index.html')

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Sirve los archivos subidos para que se puedan mostrar en el HTML."""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

