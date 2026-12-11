# Práctica 2: ingesta, calibración y procesamiento de imágenes con ROS 2

Robótica y Automatización Inteligente · Máster en Computación y Sistemas Inteligentes ·
Universidad de Deusto

**Autoras:** Ane Aizpuru y Keltse Santisteban

Paquete de ROS 2 Jazzy, `practica2_camera`, que publica la imagen de una cámara USB con
`usb_cam`, guarda 10 imágenes seguidas y distintas entre sí, calibra la cámara con
`camera_calibration` y corrige la distorsión de cada imagen con OpenCV, convirtiendo los
mensajes con `cv_bridge`.

El entorno Docker de partida (instalación, contenedores, simulación del UR3e) está descrito en
[docs/ENTORNO.md](docs/ENTORNO.md).

## Dónde se cumple cada requisito

| # | Requisito | Implementación |
|---|-----------|----------------|
| 1 | Publicador que muestre las imágenes con `usb_cam` | [`publicar_camara.launch.py`](ros_workspace/src/practica2_camera/launch/publicar_camara.launch.py) lanza `usb_cam` con [`config/usb_cam.yaml`](ros_workspace/src/practica2_camera/config/usb_cam.yaml) y un `rqt_image_view` |
| 2 | Suscriptor que ingiera 10 imágenes seguidas y distintas y las almacene | Nodo [`image_ingestor`](ros_workspace/src/practica2_camera/practica2_camera/image_ingestor.py) con el filtro [`DistinctImageFilter`](ros_workspace/src/practica2_camera/practica2_camera/distinct_image_filter.py) |
| 3 | Calibrar la cámara con `camera_calibration` | [`calibrar_camara.launch.py`](ros_workspace/src/practica2_camera/launch/calibrar_camara.launch.py); resultado en [`config/camera_calibration.yaml`](ros_workspace/src/practica2_camera/config/camera_calibration.yaml) |
| 4 | Aplicar la calibración con OpenCV, convirtiendo con `cv_bridge` | Nodo [`image_undistorter`](ros_workspace/src/practica2_camera/practica2_camera/image_undistorter.py), que lee el YAML con [`CalibrationParameters`](ros_workspace/src/practica2_camera/practica2_camera/calibration_params.py) |

## Arquitectura

![Grafo de nodos y topics con rqt_graph](pictures/rqt_graph.png)

`usb_cam` publica en `/usb_cam/image_raw`. De ese topic leen `image_ingestor`, que guarda las 10
imágenes, e `image_undistorter`, que publica la imagen corregida en `/image_undistorted`. El
calibrador `cameracalibrator` también lee `/usb_cam/image_raw`, pero solo se lanza para calibrar.

```text
ros_workspace/src/practica2_camera/
├── config/
│   ├── usb_cam.yaml                 parámetros de la cámara (640×480, MJPEG, 30 fps)
│   └── camera_calibration.yaml      calibración obtenida con camera_calibration
├── launch/
│   ├── publicar_camara.launch.py    requisito 1
│   ├── calibrar_camara.launch.py    requisito 3
│   ├── corregir_distorsion.launch.py  requisito 4
│   └── practica2.launch.py          todo junto
├── practica2_camera/
│   ├── image_ingestor.py            requisito 2: nodo
│   ├── distinct_image_filter.py     requisito 2: criterio de «imagen distinta»
│   ├── image_undistorter.py         requisito 4: nodo
│   ├── calibration_params.py        requisito 4: lectura y validación del YAML
│   └── undistortion_comparison.py   guarda la comparación original/corregida
└── test/                            flake8, pep257 y pruebas unitarias
```

## Puesta en marcha

### Cámara

La cámara usada es una **ELP USB Camera Module**. Con Linux nativo aparece directamente como
`/dev/video0`.

Con Windows y Docker Desktop hay que pasar la cámara a WSL 2 con
[`usbipd-win`](https://github.com/dorssel/usbipd-win). La primera vez, en PowerShell como
administrador:

```powershell
winget install --exact dorssel.usbipd-win
usbipd list                     # anotar el BUSID de la cámara
usbipd bind --busid <BUSID>
```

Cada vez, con Docker Desktop abierto:

```powershell
usbipd attach --wsl --busid <BUSID>
wsl -d docker-desktop -u root -e /sbin/modprobe uvcvideo
wsl -d docker-desktop -u root -e chmod 666 /dev/video0
docker compose -f docker-compose.yml -f docker-compose.camara.yml up -d desktop
```

[`docker-compose.camara.yml`](docker-compose.camara.yml) solo añade el dispositivo
`/dev/video0` al contenedor. Va aparte porque, sin cámara conectada, el contenedor no
arrancaría.

> Con `usbipd-win`, las imágenes sin comprimir (`yuyv`) llegan cortadas: solo las primeras filas
> de cada imagen. Las webcams usan transferencias USB isócronas, que `usbipd` no reenvía bien a
> WSL. Con la ELP en MJPEG llegan enteras, por eso `usb_cam.yaml` usa `pixel_format: mjpeg2rgb`.
> Con la webcam integrada de un portátil llegaban cortadas en cualquier formato.

### Compilar

Dentro del contenedor:

```bash
cd ~/ros_workspace
colcon build --symlink-install --packages-select practica2_camera
source install/setup.bash
```

## Uso

### 1. Publicar y ver la imagen

```bash
ros2 launch practica2_camera publicar_camara.launch.py video_device:=/dev/video0
```

### 2. Guardar 10 imágenes distintas

Con la cámara publicando, en otra terminal:

```bash
ros2 run practica2_camera image_ingestor
```

El nodo termina solo al reunir las 10 imágenes y las guarda como `imagen_00.png` …
`imagen_09.png` en `~/ros_workspace/captured_images` (parámetro `output_directory`).

**Criterio de «distinta».** Comparar si dos imágenes son idénticas no sirve, porque el ruido
del sensor cambia los píxeles aunque la escena esté quieta. El filtro convierte cada imagen a
gris y calcula la diferencia media en valor absoluto con **todas** las imágenes ya aceptadas, no
solo con la última: si algo se mueve y vuelve a su sitio, la imagen sería distinta de la última
pero repetiría una anterior. Se acepta si la diferencia supera el umbral de 3 niveles de gris
(parámetro `difference_threshold`).

**Justificación del umbral.** Medido con la ELP a 640×480: con la escena quieta, el ruido da
una diferencia media de 1,21 niveles como máximo; con una mano moviéndose delante se llega a 16
entre imágenes consecutivas. El umbral 3 deja margen sobre el ruido, que cambia con la luz, y
sigue detectando movimientos normales.

**«Seguidas».** Se guardan las 10 primeras imágenes que superan el filtro, en el orden en que
llegan y sin huecos en la numeración. Se escriben a disco todas al final, para que escribir un
PNG dentro del callback no retrase la recepción.

### 3. Calibrar la cámara

Con la cámara publicando y el tablero de ajedrez delante:

```bash
ros2 launch practica2_camera calibrar_camara.launch.py board_size:=8x6 square_size:=0.017
```

- `board_size` son las **esquinas interiores** del tablero, no los cuadrados: el nuestro tiene
  9×7 cuadrados, es decir, 8×6 esquinas.
- `square_size` es el lado de un cuadrado en metros, medido con regla en el tablero impreso:
  17 mm.

Se mueve el tablero por toda la imagen (cerca, lejos, en las esquinas e inclinado) hasta que se
llenan las barras X, Y, Size y Skew. Después se pulsa **CALIBRATE** y luego **SAVE**, que deja
`/tmp/calibrationdata.tar.gz`. El `ost.yaml` de dentro se copia a
`config/camera_calibration.yaml`.

El launch remapea el servicio `camera/set_camera_info` del calibrador al de `usb_cam`,
`/usb_cam/usb_cam/set_camera_info`. También pasa `--no-service-check`, porque sin él el
calibrador se cierra al arrancar si no encuentra ese servicio, por ejemplo al calibrar desde un
bag.

### 4. Corregir la distorsión

Con la cámara publicando:

```bash
ros2 launch practica2_camera corregir_distorsion.launch.py
```

Lanza `image_undistorter`, que publica `/image_undistorted`, y un visor de esa imagen. Por
defecto usa `config/camera_calibration.yaml`. Admite `calibration_file`, `input_topic`,
`output_topic` y `alpha` (0 recorta los bordes negros que deja la corrección; 1 conserva todos
los píxeles).

Para guardar la comparación original/corregida:

```bash
ros2 run practica2_camera undistortion_comparison --ros-args -p output_file:=comparacion.png
```

### Todo junto

```bash
ros2 launch practica2_camera practica2.launch.py                       # cámara y corrección
ros2 launch practica2_camera practica2.launch.py capture_images:=true  # y además las 10 imágenes
```

### Sin cámara, con un bag

Cualquiera de los pasos anteriores funciona sustituyendo la cámara por un bag grabado con ella:

```bash
ros2 bag record /usb_cam/image_raw /usb_cam/camera_info -o bag_elp   # con la cámara
ros2 bag play bag_elp --loop                                        # en lugar de la cámara
```

Los bags no se suben al repositorio (`.gitignore`).

## Resultados

### Calibración

Calibrada con la ELP a 640×480, modelo `plumb_bob`, con un error medio de reproyección de
**1,5 píxeles**:

| Parámetro | Valor |
|-----------|-------|
| fx, fy | 673,7 · 668,5 px |
| cx, cy | 337,4 · 215,5 px |
| k1, k2, p1, p2, k3 | −0,345 · 0,030 · 0,0004 · 0,0091 · 0 |

k1 negativo indica distorsión de barril: las rectas se curvan hacia fuera, más cuanto más lejos
del centro. Un error de 1,5 píxeles es aceptable, pero la corrección puede ser menos precisa en
los bordes de la imagen.

### Corrección de la distorsión

![Imagen original y corregida](pictures/comparacion_distorsion.png)

En la original, los bordes de la hoja se curvan ligeramente hacia fuera; en la corregida quedan
rectos. La corregida se ve algo ampliada porque, con `alpha=0`, se recortan los bordes negros
que deja la corrección.

Para medirlo, se detectaron las esquinas del tablero en 98 parejas de imágenes del bag y se
calculó cuánto se separan las filas y columnas de esquinas de una recta ajustada:

| Imagen | Desviación media respecto a la recta |
|--------|--------------------------------------|
| Original | 0,107 px |
| Corregida | 0,076 px (−29 %) |

La mejora es moderada porque el tablero está en el centro de la imagen, donde la distorsión de
barril es menor.

**Coste.** Los mapas de corrección se calculan una sola vez al arrancar, con
`initUndistortRectifyMap`, porque solo dependen de la calibración. Después, cada imagen es un
`remap`: unos **4 ms por imagen**, conversiones con `cv_bridge` incluidas, frente a 7,7 ms si se
llamara a `cv2.undistort` en cada imagen. Da para unas 250 imágenes por segundo, de sobra para
los 30 de la cámara.

## Decisiones de diseño

- **Un paquete Python con un nodo por fichero.** La lógica que no depende de ROS
  (`DistinctImageFilter`, `CalibrationParameters`) va en clases aparte, para poder probarla con
  tests unitarios sin lanzar nodos.
- **`usb_cam` en el espacio de nombres `usb_cam`.** `usb_cam` publica en el nombre relativo
  `image_raw`; con el espacio de nombres, el topic queda en `/usb_cam/image_raw`.
- **La imagen corregida conserva la cabecera de la original.** Así las dos tienen la misma marca
  de tiempo y se pueden emparejar exactamente, como hace `undistortion_comparison`.
- **La imagen corregida tiene su propia matriz K.** `getOptimalNewCameraMatrix` la recalcula al
  quitar la distorsión. Quien mida sobre `/image_undistorted` debe usar esa matriz, no la de la
  calibración.
- **Sin valores mágicos.** Umbrales, resoluciones, topics y tamaños son constantes con nombre o
  parámetros de ROS, con el motivo de su valor en un comentario.

## Pruebas

```bash
colcon test --packages-select practica2_camera
colcon test-result --verbose
```

Resultado: 11 tests, 0 fallos y 1 desactivado (el de copyright de la plantilla de ROS). Incluye
`ament_flake8`, `ament_pep257` y pruebas unitarias del filtro de imágenes distintas y de la
lectura del YAML de calibración.
