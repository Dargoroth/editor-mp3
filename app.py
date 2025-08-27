from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from mutagen.mp3 import MP3
from mutagen.id3 import ID3, TIT2, TPE1, TALB, TDRC, TRCK, TCON, COMM, APIC
import os

app = Flask(__name__)
app.secret_key = 'supersecretkey'  # Necesario para los mensajes flash

# Asegurarse de que exista una carpeta para subir los archivos
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        # Verificar si se subió un archivo
        if 'mp3_file' not in request.files:
            flash('No se seleccionó ningún archivo')
            return redirect(request.url)

        file = request.files['mp3_file']

        # Si el usuario no selecciona un archivo, el navegador puede
        # enviar un archivo vacío sin nombre.
        if file.filename == '':
            flash('No se seleccionó ningún archivo')
            return redirect(request.url)

        if file and file.filename.endswith('.mp3'):
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(filepath)

            # Cargar el archivo MP3 con mutagen
            audio = MP3(filepath, ID3=ID3)

            # Agregar etiquetas si no existen
            try:
                audio.add_tags()
            except Exception as e:
                pass # Las etiquetas ya existen

            # Actualizar metadatos desde el formulario
            audio.tags.add(TIT2(encoding=3, text=request.form['title']))
            audio.tags.add(TPE1(encoding=3, text=request.form['artist']))
            audio.tags.add(TALB(encoding=3, text=request.form['album']))
            audio.tags.add(TDRC(encoding=3, text=request.form['year']))
            audio.tags.add(TRCK(encoding=3, text=request.form['track_num']))
            audio.tags.add(TCON(encoding=3, text=request.form['genre']))
            audio.tags.add(COMM(encoding=3, lang='eng', desc='Comment', text=request.form['comment']))

            # Manejar la imagen del álbum
            if 'album_art' in request.files and request.files['album_art'].filename != '':
                image = request.files['album_art']
                image_data = image.read()
                audio.tags.add(
                    APIC(
                        encoding=3,
                        mime=image.mimetype,
                        type=3,  # 3 es para la portada
                        desc='Cover',
                        data=image_data
                    )
                )

            audio.save()

            # Enviar el archivo modificado para su descarga
            return send_file(filepath, as_attachment=True, download_name=file.filename)

    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)