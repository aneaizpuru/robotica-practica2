# Estado de la Práctica 2

Documento compartido para saber en qué punto está la práctica. Quien termine algo, lo marca aquí
en el mismo commit y añade una línea al registro del final.

- **Planning completo:** <https://claude.ai/artifact/XwhAGk7mzZ3qnNyAaRYtqp>
- **Repositorio:** <https://github.com/aneaizpuru/robotica-practica2>
- **Fecha de entrega:** hito interno, **domingo 13/12/2026**. Moodle marca el lunes 14/12 a las
  23:59 y el aviso del 16/11 dice «domingo 14», que no existe. Un commit fuera de plazo limita la
  nota al 75%.
- **Última actualización:** 13/12/2026

## Resumen

Los cuatro requisitos están hechos y probados, el paquete compila y `colcon test` pasa (11 tests,
0 fallos). La cámara de referencia es la **ELP USB Camera Module de Ane**; en su portátil llega
entera a Docker con `usbipd-win`, pero solo en MJPEG.

## Revisión final (13/12)

Comprobado:

- `colcon build` y `colcon test` sobre la rama `feature/captura`: 11 tests, 0 fallos, 1 desactivado.
- Todos los enlaces del README apuntan a ficheros que existen.
- Ningún commit lleva `Co-Authored-By`. Commits: 6 de Keltse y 6 de Ane (contando el inicial).
- T4 con el bag: probado el 11/12 (ver bloque B).
- T2 con el bag: el nodo acepta solo 1 imagen, y es lo correcto: la escena del bag está quieta
  (diferencia máxima entre imágenes 0,85, por debajo del ruido de 1,21 y del umbral de 3). T2 se
  probó con la cámara en directo.

Antes de entregar:

- [ ] ⚠️ **Unir `feature/captura` en `main`.** `main` en GitHub se quedó en el commit de Ane del
  10/12: le faltan los commits de Keltse del 11/12 (launch de calibración, comparación de T4,
  README). El profesor verá `main`.
- [ ] ⚠️ **Dar acceso al profesor.** El repo es privado; solo Ane, como propietaria, puede añadirle
  como colaborador.
- [ ] ⚠️ **Comprobar en GitHub que cada commit aparece con la cuenta de su autora.** Los de Keltse
  llevan `k.santisteban@opendeusto.es` y los de Ane `aizpuru.ane@gmail.com`; si ese email no está
  verificado en la cuenta de GitHub, el commit no se atribuye a nadie.

## Paquete `practica2_camera`

```text
ros_workspace/src/practica2_camera/
├── package.xml          dependencias: rclpy, sensor_msgs, cv_bridge, usb_cam, camera_calibration…
├── setup.py             instala launch/*.launch.py y config/*.yaml; aquí se registran los nodos
├── launch/              T1 y launch final
├── config/              parámetros de la cámara (T1) y YAML de calibración (T3)
├── practica2_camera/    código Python: un fichero por nodo (T2, T4)
└── test/                flake8, pep257 y copyright (este último desactivado)
```

Para añadir un nodo: crear `practica2_camera/<nodo>.py` con una función `main()` y registrarlo en
`entry_points` de `setup.py` (hay un ejemplo comentado). Compilar con
`colcon build --symlink-install --packages-select practica2_camera`.

## Calendario

Replanificado el 10/12.

| Hasta | Hito |
|-------|------|
| 10/12 | ELP funcionando en Docker (o plan B: PC del laboratorio) y T1 |
| 11/12 | T2 (ingesta), T3 (calibración) y bag para Keltse |
| 12/12 | T4 con la calibración real y T5: launch final, `colcon test`, README y revisión cruzada |
| 13/12 | Margen para imprevistos. **Último commit** y comprobar que el repo es accesible |

## Requisitos del enunciado

Nota: 90% requisitos + 10% calidad de código. El enunciado actual no tiene parte opcional.

| # | Requisito | Tarea | Responsable | Estado |
|---|-----------|-------|-------------|--------|
| 1 | Publicador que muestre las imágenes con `usb_cam` | T1 | Ane | ✅ Probado con la ELP |
| 2 | Suscriptor que guarde 10 imágenes seguidas y distintas | T2 | Ane | ✅ Probado con la ELP |
| 3 | Calibrar con `camera_calibration` | T3 | Ane | ✅ Calibrada con la ELP |
| 4 | Aplicar la calibración con OpenCV, convirtiendo con `cv_bridge` | T4 | Keltse | ✅ Probado con el bag de la ELP y la calibración real |

Leyenda: ⬜ sin empezar · 🟨 en curso · ✅ hecho · ⚠️ bloqueado

## Tareas

### T0 · Repo, cámara y contrato (conjunta)

- [x] Crear el repo con el entorno del profesor sin su historial (Ane, 09/11)
- [x] Añadir `camera_calibration` a los Dockerfiles (Keltse, 17/11)
- [x] Añadir `docker-compose.camara.yml` para pasar la webcam al contenedor (Keltse, 17/11)
- [x] Quitar los ficheros `*:Zone.Identifier` que impedían clonar en Windows (Keltse, 17/11)
- [x] Comprobar que la imagen reconstruida trae `camera_calibration` (Keltse, 30/11)
- [x] Cámara ELP funcionando en Docker en el portátil de Ane (10/12)
- [x] Elegir la cámara de referencia: ELP USB Camera Module, de Ane (10/12)
- [x] Decidir quién hace el bloque A y quién el B: A Ane, B Keltse (30/11); revisado el 10/12, lo
  que necesita cámara pasa a Ane
- [x] Crear el esqueleto del paquete `practica2_camera` (Keltse, 30/11)
- [x] Imprimir el tablero de ajedrez y medir el lado del cuadrado: 17 mm (Ane, 10/12)

### Bloque A · Captura y calibración (Ane, rama `feature/captura`)

- [x] **T1** Launch `publicar_camara.launch.py`: `usb_cam` + `rqt_image_view`, con la configuración en
  `config/usb_cam.yaml`
- [x] **T1** Probado con la ELP: 640×480 a unas 30 imágenes por segundo, enteras (10/12)
- [x] **T2** Nodo `ImageIngestor`: 10 imágenes distintas, con umbral 3 (ruido medido con la escena
  quieta: 1,21 como máximo). Probado con la ELP (10/12)
- [x] **T3** Calibrada con la ELP y guardada en `config/camera_calibration.yaml` (10/12). Error medio de
  1,5 píxeles: la corrección puede ser imprecisa en los bordes
- [x] Grabar un bag con la ELP y pasárselo a Keltse por Drive (10/12)

### Bloque B · Corrección de la distorsión (Keltse, rama `feature/calibracion`)

- [x] **T3** Launch `calibrar_camara.launch.py` con el tamaño del tablero como argumento
- [x] **T3** Arreglado el cierre al arrancar: se remapea `camera/set_camera_info` a
  `/usb_cam/usb_cam/set_camera_info` y se pasa `--no-service-check` para poder calibrar desde un
  bag. Lado por defecto: 17 mm (Keltse, 11/12)
- [x] **T4** Clase `CalibrationParameters`: lee y valida el YAML del calibrador (con tests)
- [x] **T4** Nodo `ImageUndistorter`: convierte con `cv_bridge`, corrige con
  `initUndistortRectifyMap` + `remap` y publica `/image_undistorted`
- [x] **T4** Launch `corregir_distorsion.launch.py` con el nodo y `rqt_image_view`
- [x] **T4** Probado con la webcam y una calibración inventada: recibe de `/usb_cam/image_raw` y
  publica la imagen corregida (30/11)
- [x] **T4** Nodo `UndistortionComparison`: empareja original y corregida por marca de tiempo y
  guarda las dos lado a lado (Keltse, 11/12)
- [x] **T4** Probado con `bag_elp` y la calibración de Ane; comparación guardada en
  `pictures/comparacion_distorsion.png` (Keltse, 11/12). Resultados:
  - Rectitud: en 98 parejas con el tablero detectado (8×6 esquinas), la desviación media de las
    filas y columnas de esquinas respecto a una recta baja de 0,107 px a 0,076 px (−29 %). La
    mejora es pequeña porque el tablero está en el centro, donde la distorsión es menor.
  - Coste: unos 4 ms por imagen (`cv_bridge` + `remap` + `cv_bridge`), frente a 7,7 ms de
    `cv2.undistort` solo; da para unas 250 imágenes/s, de sobra para los 30 de la cámara.

### T5 · Cierre (conjunta)

- [x] Launch final `practica2.launch.py` y captura de `rqt_graph` en `pictures/rqt_graph.png`
  (Ane, 10/12)
- [x] `colcon test` en verde con todo el código: 11 tests, 0 fallos, 1 desactivado (copyright)
  (Keltse, 11/12)
- [x] README de la práctica en la raíz: requisitos, cámara, uso, calibración y resultados. El
  README del entorno pasa a `docs/ENTORNO.md` (Keltse, 11/12)
- [ ] Revisión del README por Ane (sobre todo la parte de T1, T2 y T3)
- [ ] Decidir si se suben las 10 imágenes capturadas como prueba del requisito 2
- [ ] Revisar los autores de los commits y que el repo sea accesible para el profesor

## Contrato entre bloques

| Elemento | Formato | Produce | Usa |
|----------|---------|---------|-----|
| Imagen en crudo | `/usb_cam/image_raw`, `sensor_msgs/Image`, 640×480, `bgr8` al convertir | A | A y B |
| Calibración | `config/camera_calibration.yaml` (el `ost.yaml` del calibrador) | A | B |
| Imagen corregida | `/image_undistorted`, `sensor_msgs/Image` | B | visor |
| Imágenes guardadas | Carpeta por parámetro, `imagen_00.png` … `imagen_09.png` | A | entrega |

## Cómo arrancar la cámara (Windows)

Solo la primera vez, en PowerShell como administrador:

```powershell
winget install --exact dorssel.usbipd-win
usbipd list                  # buscar "Integrated Camera" y su BUSID
usbipd bind --busid <BUSID>
```

Cada vez, con Docker Desktop abierto:

```powershell
usbipd attach --wsl --busid <BUSID>
wsl -d docker-desktop -u root -e /sbin/modprobe uvcvideo
wsl -d docker-desktop -u root -e chmod 666 /dev/video0
docker compose -f docker-compose.yml -f docker-compose.camara.yml up -d desktop
```

Para devolver la cámara a Windows: `usbipd detach --busid <BUSID>`.

| Persona | Sistema | BUSID | ¿Funciona en Docker? |
|---------|---------|-------|----------------------|
| Keltse | Windows 11 | `1-6` | ⚠️ Llegan imágenes, pero cortadas: solo las primeras 5–25 filas de 480 |
| Ane (ELP) | Windows 11 | `1-2` | ✅ En MJPEG; en YUYV llega cortada |

⚠️ **Problema con `usbipd-win` (30/11):** las webcams envían por transferencias USB isócronas, que
`usbipd` no reenvía bien a WSL (`dmesg` muestra `vhci_hcd: urb->status -104`). Probado sin éxito:
`yuyv` y `mjpeg`, 640×480 y 320×240, menos fotogramas por segundo y `uvcvideo quirks=128`. Antes de
dar la cámara por buena hay que mirar una imagen entera, no solo que el topic publique.

## Decisiones tomadas

- Cámara propia (ELP) en lugar de la del laboratorio (el profesor permitía usar la del portátil).
- Un único paquete Python con un nodo por fichero.
- Cámara de referencia: la ELP de Ane. Keltse no necesita cámara: trabaja con un bag grabado con
  ella (`ros2 bag record /usb_cam/image_raw /usb_cam/camera_info`). Los bags no van a Git.
- `usb_cam` se lanza con `namespace='usb_cam'` para que publique en `/usb_cam/image_raw`.
- OpenCV de la imagen: 4.6.0.
- Sin líneas `Co-Authored-By` en los commits: no puede haber contribuidores externos.

## Preguntas abiertas

- [x] **Cómo usar la cámara desde Windows.** Resuelto con la ELP: `usbipd-win` y MJPEG.
- [x] **Fecha de entrega:** 13/12/2026 como hito interno (ver arriba).
- [x] ¿Siguen existiendo los retos opcionales? No: el profesor los quitó (avisos del 09/11 y 16/11).
- [ ] «Un script en Python» y «un paquete propio»: lo interpretamos como un paquete con varios
  nodos.
- [ ] «Crear un publicador con `usb_cam`»: lo interpretamos como lanzar y configurar `usb_cam`
  desde nuestro paquete, sin programar otro publicador.

## Siguientes pasos

1. **Ane:** revisión cruzada, unir las ramas en `main` y dar acceso al profesor.
2. **Keltse:** arreglar `calibrar_camara.launch.py`, que se cierra al arrancar: falta remapear
   `camera/set_camera_info` a `/usb_cam/usb_cam/set_camera_info`. README y, con el bag y el YAML de Ane, la prueba real de T4.

## Registro

| Fecha | Quién | Qué |
|-------|-------|-----|
| 09/11 | Ane | Repo creado con el entorno inicial |
| 17/11 | Keltse | Cámara del portátil probada en Docker con `usbipd-win` |
| 17/11 | Keltse | `camera_calibration` en los Dockerfiles y `docker-compose.camara.yml` |
| 17/11 | Keltse | Eliminados los ficheros `Zone.Identifier` |
| 30/11 | Keltse | Creado `ESTADO.md`. Fecha de entrega: 13/12 |
| 30/11 | Keltse | Esqueleto del paquete `practica2_camera`; `camera_calibration` confirmado en la imagen |
| 30/11 | Keltse | Reparto: A Ane, B Keltse. T4 hecho (`ImageUndistorter`) y launch de calibración |
| 30/11 | Keltse | ⚠️ Con `usbipd-win` la webcam da imágenes cortadas: bloquea T1 y T3 con cámara real |
| 10/12 | Ane | Reparto revisado: la cámara es la ELP de Ane; T3 pasa a Ane |
| 10/12 | Ane | T1: `publicar_camara.launch.py` y `config/usb_cam.yaml`, probados con la ELP |
| 10/12 | Ane | T2: nodo `ImageIngestor` y filtro de imágenes distintas, con tests |
| 10/12 | Ane | T3: cámara calibrada (`config/camera_calibration.yaml`) |
| 10/12 | Ane | T5: launch final y captura de `rqt_graph`; bag para Keltse en Drive |
| 11/12 | Keltse | Arreglado `calibrar_camara.launch.py` (remapeo del servicio) y nodo de comparación de T4 |
| 11/12 | Keltse | `colcon test` en verde con el código de las dos |
| 11/12 | Keltse | T4 probado con el bag: comparación en `pictures/` y medida de rectitud y coste |
| 11/12 | Keltse | README de la práctica; README del entorno movido a `docs/ENTORNO.md` |
| 13/12 | Keltse | Revisión final: build y tests en verde, enlaces del README, T2 comprobado con el bag; pendiente unir en `main` y dar acceso |
