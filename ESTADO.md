# Estado de la Práctica 2

Documento compartido para saber en qué punto está la práctica. Quien termine algo, lo marca aquí
en el mismo commit y añade una línea al registro del final.

- **Planning completo:** <https://claude.ai/artifact/XwhAGk7mzZ3qnNyAaRYtqp>
- **Repositorio:** <https://github.com/aneaizpuru/robotica-practica2>
- **Fecha de entrega:** **13/12/2026** (hora sin confirmar). Ningún commit después de la hora
  límite: cuenta como entrega tardía.
- **Última actualización:** 30/11/2026

## Resumen

El entorno está listo y la cámara del portátil funciona dentro de Docker (probado en el portátil de
Keltse). **Todavía no hay código de la práctica:** falta crear el paquete y los cuatro requisitos
están sin empezar.

## Calendario

Quedan 13 días desde el 30/11. Dejamos el 13/12 solo como margen.

| Hasta | Hito |
|-------|------|
| 03/12 | T0 cerrado: reparto, esqueleto del paquete, cámara en los dos portátiles, tablero impreso |
| 07/12 | T1 (publicador) y T3 (calibración con la cámara de referencia) |
| 10/12 | T2 (ingesta) y T4 (aplicar la calibración) |
| 12/12 | T5: launch final, `colcon test`, README y revisión cruzada del código. **Último commit** |
| 13/12 | Solo margen para imprevistos. Comprobar que el repo es accesible |

## Requisitos del enunciado

Nota: 90% requisitos + 10% calidad de código. El enunciado actual no tiene parte opcional.

| # | Requisito | Tarea | Responsable | Estado |
|---|-----------|-------|-------------|--------|
| 1 | Publicador que muestre las imágenes con `usb_cam` | T1 | A (sin asignar) | ⬜ Sin empezar |
| 2 | Suscriptor que guarde 10 imágenes seguidas y distintas | T2 | A (sin asignar) | ⬜ Sin empezar |
| 3 | Calibrar con `camera_calibration` | T3 | B (sin asignar) | ⬜ Sin empezar |
| 4 | Aplicar la calibración con OpenCV, convirtiendo con `cv_bridge` | T4 | B (sin asignar) | ⬜ Sin empezar |

Leyenda: ⬜ sin empezar · 🟨 en curso · ✅ hecho · ⚠️ bloqueado

## Tareas

### T0 · Repo, cámara y contrato (conjunta)

- [x] Crear el repo con el entorno del profesor sin su historial (Ane, 09/11)
- [x] Añadir `camera_calibration` a los Dockerfiles (Keltse, 17/11)
- [x] Añadir `docker-compose.camara.yml` para pasar la webcam al contenedor (Keltse, 17/11)
- [x] Quitar los ficheros `*:Zone.Identifier` que impedían clonar en Windows (Keltse, 17/11)
- [x] Cámara funcionando en Docker en el portátil de Keltse (17/11)
- [ ] Comprobar que la imagen reconstruida trae `camera_calibration`
- [ ] Cámara funcionando en el portátil de Ane
- [ ] Elegir la cámara de referencia (la que se usa para calibrar y para las 10 imágenes finales)
- [ ] Decidir quién hace el bloque A y quién el B
- [ ] Crear el esqueleto del paquete `practica2_camera`
- [ ] Imprimir el tablero de ajedrez, pegarlo en algo rígido y medir el lado del cuadrado

### Bloque A · Captura

- [ ] **T1** Launch con `usb_cam` + `rqt_image_view`, con la configuración en `config/`
- [ ] **T2** Nodo `ImageIngestor`: 10 imágenes distintas, umbral justificado midiendo el ruido

### Bloque B · Calibración

- [ ] **T3** Calibrar con `cameracalibrator` y guardar el YAML en `config/`
- [ ] **T4** Nodo `ImageUndistorter`: lee K y D, convierte con `cv_bridge`, publica `/image_undistorted`

### T5 · Cierre (conjunta)

- [ ] Launch final que arranque todo y captura de `rqt_graph`
- [ ] `colcon test` en verde (`ament_flake8`, `ament_pep257`)
- [ ] README de la práctica: cómo conectar la cámara, cómo lanzar cada parte, cómo se calibró
- [ ] Revisar los autores de los commits y que el repo sea accesible para el profesor

## Contrato entre bloques

| Elemento | Formato | Produce | Usa |
|----------|---------|---------|-----|
| Imagen en crudo | `/usb_cam/image_raw`, `sensor_msgs/Image`, 640×480, `bgr8` al convertir | A | A y B |
| Calibración | `config/camera_calibration.yaml` (el `ost.yaml` del calibrador) | B | B |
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
| Keltse | Windows 11 | `1-6` | ✅ 640×480 `yuyv`, ~27 Hz |
| Ane | ? | ? | ⬜ Sin probar |

## Decisiones tomadas

- Cámara del portátil en lugar de la del laboratorio (permitido por el profesor).
- Un único paquete Python con un nodo por fichero.
- Una sola cámara de referencia para los resultados finales; la otra persona puede trabajar con un
  bag grabado con ella (`ros2 bag record /usb_cam/image_raw /usb_cam/camera_info`). Los bags no
  van a Git.
- `usb_cam` se lanza con `namespace='usb_cam'` para que publique en `/usb_cam/image_raw`.
- OpenCV de la imagen: 4.6.0.
- Sin líneas `Co-Authored-By` en los commits: no puede haber contribuidores externos.

## Preguntas abiertas

- [x] **Fecha de entrega:** 13/12/2026.
- [ ] **Hora límite** del 13/12.
- [ ] ¿Siguen existiendo los retos opcionales? El índice del enunciado nombra una «Parte 2» que no
  aparece en el documento.
- [ ] «Un script en Python» y «un paquete propio»: lo interpretamos como un paquete con varios
  nodos.
- [ ] «Crear un publicador con `usb_cam`»: lo interpretamos como lanzar y configurar `usb_cam`
  desde nuestro paquete, sin programar otro publicador.

## Siguientes pasos

1. **Las dos:** cerrar el reparto de bloques y preguntar al profesor la hora límite y las dudas de
   arriba.
2. **Keltse:** arrancar Docker y comprobar que la imagen trae `camera_calibration`; si no, volver a
   construirla con `docker compose build desktop`.
3. **Ane:** `git pull` y probar la cámara en su portátil siguiendo la sección de arriba.
4. **Quien empiece:** crear el esqueleto del paquete para que cada una pueda trabajar en su rama.
5. Imprimir el tablero para la calibración.

## Registro

| Fecha | Quién | Qué |
|-------|-------|-----|
| 09/11 | Ane | Repo creado con el entorno inicial |
| 17/11 | Keltse | Cámara del portátil probada en Docker con `usbipd-win` |
| 17/11 | Keltse | `camera_calibration` en los Dockerfiles y `docker-compose.camara.yml` |
| 17/11 | Keltse | Eliminados los ficheros `Zone.Identifier` |
| 30/11 | Keltse | Creado `ESTADO.md`. Fecha de entrega: 13/12 |
