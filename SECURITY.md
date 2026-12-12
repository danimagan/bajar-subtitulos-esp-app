# Política de seguridad

## Versiones con soporte

Solo se corrige la última versión publicada en *Releases*. Si usas una anterior, actualiza antes
de informar: el instalador nuevo se instala encima del anterior. La 3.0.1 y las anteriores no se actualizan
solas: hay que instalar la última a mano una vez.

## Cómo avisar de un problema de seguridad

Avisa **en privado**, no en una issue:

- Si tienes acceso al repositorio, crea un aviso de seguridad borrador en la pestaña
  **Security › Advisories › New draft security advisory**.
- Si no, escribe directamente a quien mantiene el proyecto.

Explica qué ocurre, con qué versión y cómo reproducirlo. Si hace falta un archivo de ejemplo (un
subtítulo o un vídeo manipulado), descríbelo o genéralo con un script pequeño; no adjuntes
material con derechos de autor.

## Qué entra en el alcance

- La app (`app/`) y el núcleo (`subtitulos/`): lectura de pistas incrustadas en MKV y MP4,
  descarga, validación y guardado de subtítulos, configuración y credenciales.
- El ejecutable, el instalador y la versión portable que se publican en *Releases*.
- Las actualizaciones automáticas (`app/actualizar.py` y `app/firma.py`).

Fuera del alcance: fallos de los proveedores de subtítulos, de [subliminal](https://github.com/Diaoul/subliminal) y demás dependencias
(avisa a sus autores) y de los reproductores de vídeo.

## Medidas que ya aplica

- Todo lo que llega de fuera (subtítulos, nombres de pistas, identificadores de los proveedores)
  se trata como datos no fiables:
  - Los subtítulos se guardan sin caracteres de control ni de dirección del texto.
  - Lo que se muestra en pantalla va siempre en una sola línea.
- La lectura de vídeos tiene límites de tamaño y de número de elementos, para que un archivo
  corrupto o manipulado no cuelgue el programa ni agote la memoria. Hay pruebas automáticas para
  esto en `tests/test_seguridad.py`.
- Los subtítulos de tamaño anormal se descartan.
- Las contraseñas de OpenSubtitles (.org y .com) se guardan en el Administrador de credenciales de
  Windows, nunca en un archivo.
- Antes de sustituir un subtítulo, se guarda una copia en `%USERPROFILE%\.subtitulos-esp\backup`.
- Los límites de búsqueda por tanda evitan saturar a los proveedores.
- Actualizaciones:
  - Solo se descargan archivos de las Releases de este repositorio, con el nombre exacto que
    genera el workflow.
  - Solo se instala lo que pasa las dos comprobaciones:
    - **Huella**: su SHA-256 coincide con la que publica GitHub.
    - **Firma**: su `<archivo>.minisig` es de la clave del autor ([minisign](https://github.com/jedisct1/minisign),
      Ed25519). La app lleva la clave pública en `app/firma.py` y la comprueba con
      [cryptography](https://github.com/pyca/cryptography). La clave secreta no está en el repositorio, así
      que cambiar los archivos de una Release no basta para que la app los acepte.
  - La firma incluye el nombre del archivo, que lleva la versión: una versión antigua, aunque su firma sea
    auténtica, no se puede hacer pasar por una nueva.
  - Si falta la huella o la firma, la app no instala nada: solo avisa y abre la página de descarga.
  - Nunca se instala nada sin que el usuario pulse *Actualizar*.
  - Las notas de la versión se muestran como texto plano.
  - Cada Release incluye `SHA256SUMS.txt` y, desde la 3.0.2, la firma y una atestación de procedencia de
    GitHub que se pueden comprobar a mano (ver
    [*Comprobar la descarga*](README.md#comprobar-la-descarga) en el README).
- El traductor, que se descarga aparte, solo se acepta si su SHA-256 es el que está escrito en el código
  (`subtitulos/modelo.py`).
