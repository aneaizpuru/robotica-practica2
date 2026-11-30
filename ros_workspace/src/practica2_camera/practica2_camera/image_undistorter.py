"""Nodo que corrige la distorsión de la cámara con los parámetros de camera_calibration."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
import cv2
from cv_bridge import CvBridge, CvBridgeError
import numpy as np
from practica2_camera.calibration_params import CalibrationParameters
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image

NODE_NAME = 'image_undistorter'
PACKAGE_NAME = 'practica2_camera'
CONFIG_FOLDER = 'config'
DEFAULT_CALIBRATION_FILE = 'camera_calibration.yaml'
DEFAULT_INPUT_TOPIC = '/usb_cam/image_raw'
DEFAULT_OUTPUT_TOPIC = '/image_undistorted'
# alpha de getOptimalNewCameraMatrix: 0 recorta la imagen para que no queden bordes negros
# tras corregir; 1 conserva todos los píxeles originales aunque aparezcan zonas vacías.
DEFAULT_ALPHA = 0.0
IMAGE_ENCODING = 'bgr8'
QUEUE_SIZE = 10
# Para no llenar la consola con un aviso por imagen si llega un tamaño que no corresponde.
WARNING_THROTTLE_SECONDS = 5.0


class ImageUndistorter(Node):
    """
    Suscriptor que aplica la calibración a cada imagen y publica la imagen corregida.

    La conversión entre sensor_msgs/Image y OpenCV se hace con cv_bridge. Los mapas de
    corrección se calculan una sola vez al arrancar, porque solo dependen de la calibración;
    después, corregir cada imagen es un remap, mucho más barato que llamar a cv2.undistort.
    """

    def __init__(self) -> None:
        """
        Lee los parámetros, carga la calibración y prepara la suscripción y el publicador.

        Raises
        ------
        FileNotFoundError
            Si no existe el fichero de calibración.
        ValueError
            Si el fichero de calibración no es válido.

        """
        super().__init__(NODE_NAME)

        self.declare_parameter('calibration_file', '')
        self.declare_parameter('input_topic', DEFAULT_INPUT_TOPIC)
        self.declare_parameter('output_topic', DEFAULT_OUTPUT_TOPIC)
        self.declare_parameter('alpha', DEFAULT_ALPHA)

        calibration_path = self._resolve_calibration_path(
            self.get_parameter('calibration_file').get_parameter_value().string_value)
        alpha: float = self.get_parameter('alpha').get_parameter_value().double_value
        input_topic: str = self.get_parameter('input_topic').get_parameter_value().string_value
        output_topic: str = self.get_parameter('output_topic').get_parameter_value().string_value

        self._calibration = CalibrationParameters.from_yaml(calibration_path)
        self._bridge = CvBridge()
        self._map_coordinates, self._map_interpolation = self._build_undistortion_maps(alpha)

        self._publisher = self.create_publisher(Image, output_topic, QUEUE_SIZE)
        self.create_subscription(Image, input_topic, self._on_image, QUEUE_SIZE)

        width, height = self._calibration.image_size
        self.get_logger().info(
            f'Calibración cargada de {calibration_path} ({width}x{height}, '
            f'{self._calibration.distortion_model}). {input_topic} -> {output_topic}')

    def _resolve_calibration_path(self, configured_path: str) -> Path:
        """
        Decide qué fichero de calibración usar.

        Parameters
        ----------
        configured_path : str
            Valor del parámetro 'calibration_file'. Si está vacío, se usa el YAML instalado
            en la carpeta config del paquete.

        Returns
        -------
        Path
            Ruta al fichero de calibración.

        """
        if configured_path:
            return Path(configured_path)
        package_share = Path(get_package_share_directory(PACKAGE_NAME))
        return package_share / CONFIG_FOLDER / DEFAULT_CALIBRATION_FILE

    def _build_undistortion_maps(self, alpha: float) -> tuple[np.ndarray, np.ndarray]:
        """
        Calcula los mapas que llevan cada píxel corregido a su posición en la imagen original.

        Parameters
        ----------
        alpha : float
            Escalado libre entre 0 y 1 de getOptimalNewCameraMatrix.

        Returns
        -------
        tuple[np.ndarray, np.ndarray]
            Los dos mapas que espera cv2.remap.

        """
        image_size = self._calibration.image_size
        camera_matrix = self._calibration.camera_matrix
        distortion = self._calibration.distortion_coefficients

        # Al quitar la distorsión cambia el campo de visión útil, así que la imagen corregida
        # tiene su propia matriz K. Quien mida sobre /image_undistorted debe usar esta.
        new_camera_matrix, _ = cv2.getOptimalNewCameraMatrix(
            camera_matrix, distortion, image_size, alpha, image_size)

        # Sin rectificación estéreo, la rotación R es None (identidad). CV_16SC2 es el formato
        # de mapa en coma fija, más rápido en remap que dos mapas en float32.
        return cv2.initUndistortRectifyMap(
            camera_matrix, distortion, None, new_camera_matrix, image_size, cv2.CV_16SC2)

    def _on_image(self, message: Image) -> None:
        """
        Corrige una imagen recibida y la publica.

        Parameters
        ----------
        message : Image
            Imagen sin corregir que llega del topic de entrada.

        """
        try:
            frame = self._bridge.imgmsg_to_cv2(message, desired_encoding=IMAGE_ENCODING)
        except CvBridgeError as error:
            self.get_logger().error(f'No se pudo convertir la imagen con cv_bridge: {error}')
            return

        frame_height, frame_width = frame.shape[:2]
        if (frame_width, frame_height) != self._calibration.image_size:
            # La calibración solo vale para la resolución con la que se hizo.
            self.get_logger().warning(
                f'La imagen mide {frame_width}x{frame_height} y la calibración es para '
                f'{self._calibration.image_width}x{self._calibration.image_height}. '
                'Se descarta.',
                throttle_duration_sec=WARNING_THROTTLE_SECONDS)
            return

        corrected = cv2.remap(
            frame, self._map_coordinates, self._map_interpolation, cv2.INTER_LINEAR)

        output = self._bridge.cv2_to_imgmsg(corrected, encoding=IMAGE_ENCODING)
        # Misma marca de tiempo y frame_id que la original, para poder emparejarlas.
        output.header = message.header
        self._publisher.publish(output)


def main(args: list[str] | None = None) -> None:
    """
    Arranca el nodo image_undistorter.

    Parameters
    ----------
    args : list[str] | None
        Argumentos de línea de comandos para rclpy.

    """
    rclpy.init(args=args)
    try:
        node = ImageUndistorter()
    except (FileNotFoundError, ValueError) as error:
        rclpy.logging.get_logger(NODE_NAME).fatal(str(error))
        rclpy.try_shutdown()
        return

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
