"""Nodo que ingiere de un topic 10 imágenes seguidas y distintas entre sí y las guarda."""

from pathlib import Path

import cv2
from cv_bridge import CvBridge, CvBridgeError
import numpy as np
from practica2_camera.distinct_image_filter import DistinctImageFilter
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import Image

NODE_NAME = 'image_ingestor'
DEFAULT_INPUT_TOPIC = '/usb_cam/image_raw'
# Carpeta del workspace porque está compartida con el equipo anfitrión.
DEFAULT_OUTPUT_DIRECTORY = str(Path.home() / 'ros_workspace' / 'captured_images')
# Medido con la ELP a 640x480: con la escena quieta, la diferencia media debida al ruido llega
# como máximo a 1,21 niveles de gris; con una mano moviéndose delante se alcanzan 16 entre
# imágenes consecutivas. 3 deja margen sobre el ruido, que cambia con la luz, y sigue
# detectando movimientos normales.
DEFAULT_DIFFERENCE_THRESHOLD = 3.0
IMAGE_COUNT = 10
IMAGE_ENCODING = 'bgr8'
# Con un entero, ROS 2 usa QoS RELIABLE. Con BEST_EFFORT se perdían casi todas las imágenes.
QUEUE_SIZE = 10
SPIN_TIMEOUT_SECONDS = 0.5


class ImageIngestor(Node):
    """
    Suscriptor que reúne imágenes distintas entre sí y las guarda en disco.

    Las imágenes se guardan todas juntas al final: escribir un PNG dentro del callback lo
    retrasaría y se perderían imágenes seguidas, y además así nunca se mezclan en la carpeta
    imágenes de dos capturas.
    """

    def __init__(self) -> None:
        """Lee los parámetros y prepara el filtro y la suscripción."""
        super().__init__(NODE_NAME)

        self.declare_parameter('input_topic', DEFAULT_INPUT_TOPIC)
        self.declare_parameter('output_directory', DEFAULT_OUTPUT_DIRECTORY)
        self.declare_parameter('difference_threshold', DEFAULT_DIFFERENCE_THRESHOLD)

        input_topic: str = self.get_parameter('input_topic').get_parameter_value().string_value
        threshold: float = self.get_parameter(
            'difference_threshold').get_parameter_value().double_value
        self._output_directory = Path(
            self.get_parameter('output_directory').get_parameter_value().string_value)

        self._bridge = CvBridge()
        self._filter = DistinctImageFilter(threshold)
        self._images: list[np.ndarray] = []

        self.create_subscription(Image, input_topic, self._on_image, QUEUE_SIZE)
        self.get_logger().info(
            f'Esperando {IMAGE_COUNT} imágenes distintas de {input_topic} (umbral {threshold})')

    @property
    def is_complete(self) -> bool:
        """
        Indica si ya se han reunido todas las imágenes.

        Returns
        -------
        bool
            True cuando hay IMAGE_COUNT imágenes.

        """
        return len(self._images) >= IMAGE_COUNT

    def save_images(self) -> None:
        """
        Guarda las imágenes reunidas, sustituyendo las de una captura anterior.

        Raises
        ------
        OSError
            Si no se puede crear la carpeta o escribir alguna imagen.

        """
        self._output_directory.mkdir(parents=True, exist_ok=True)
        for index, image in enumerate(self._images):
            image_path = self._output_directory / f'imagen_{index:02d}.png'
            # imwrite no lanza una excepción si falla: devuelve False.
            if not cv2.imwrite(str(image_path), image):
                raise OSError(f'No se pudo guardar {image_path}')
        self.get_logger().info(
            f'{len(self._images)} imágenes guardadas en {self._output_directory}')

    def _on_image(self, message: Image) -> None:
        """
        Convierte una imagen recibida y la conserva si es distinta de las anteriores.

        Parameters
        ----------
        message : Image
            Imagen que llega del topic de entrada.

        """
        if self.is_complete:
            return
        try:
            image = self._bridge.imgmsg_to_cv2(message, desired_encoding=IMAGE_ENCODING)
        except CvBridgeError as error:
            self.get_logger().error(f'No se pudo convertir la imagen con cv_bridge: {error}')
            return

        if self._filter.accept(image):
            self._images.append(image)
            self.get_logger().info(f'Imagen {len(self._images)}/{IMAGE_COUNT} aceptada')


def main(args: list[str] | None = None) -> None:
    """
    Arranca el nodo image_ingestor y lo para cuando tiene todas las imágenes.

    Parameters
    ----------
    args : list[str] | None
        Argumentos de línea de comandos para rclpy.

    """
    rclpy.init(args=args)
    node = ImageIngestor()
    try:
        # Con rclpy.spin el nodo no terminaría nunca; así se comprueba si ya ha acabado.
        while rclpy.ok() and not node.is_complete:
            rclpy.spin_once(node, timeout_sec=SPIN_TIMEOUT_SECONDS)
        if node.is_complete:
            node.save_images()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except OSError as error:
        node.get_logger().fatal(str(error))
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
