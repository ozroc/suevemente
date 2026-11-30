# Web de autor: DDS, MIGA y SueveMente

1. Crea un repositorio publico en GitHub llamado `TU_USUARIO.github.io` (o cualquier nombre para una web de proyecto), con rama `main`.
2. Descomprime el ZIP y sube todos los archivos y carpetas, incluida `.github`, a la raiz del repositorio. Con Git local: `git add . && git commit -m "Web inicial" && git push -u origin main`.
3. En Settings > Pages > Build and deployment > Source selecciona GitHub Actions.
4. En Settings > Actions > General comprueba que Actions esta permitido y que el workflow puede escribir en el repositorio. La rama main debe permitir el commit automatico.
5. En Actions > Actualizar SueveMente y publicar web > Run workflow, selecciona main y ejecuta. La URL aparecera en el despliegue.

El workflow consulta el RSS cada seis horas (UTC, minuto 23), conserva el historico por URL y publica solo index.html. Si falla el RSS, conserva el catalogo anterior. No requiere claves ni intermediarios. GitHub puede retrasar o desactivar tareas programadas por inactividad. Las imagenes de articulos se sirven desde Substack.

Para editar el diseno, modifica template.html, conservando los tres marcadores @@...@@. Para regenerar localmente: `python3 scripts/update_blog.py --offline`. Para actualizar con un RSS descargado: `python3 scripts/update_blog.py --rss feed.rss`. No edites index.html directamente: se regenera.

El catalogo inicial contiene los 20 articulos disponibles en el RSS facilitado; no necesariamente todo el archivo historico de Substack. No se eliminan articulos antiguos automaticamente.
