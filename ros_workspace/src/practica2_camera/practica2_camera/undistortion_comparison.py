"""Nodo que guarda una imagen con la original y la corregida lado a lado."""

from pathlib import Path

import cv2
from cv_bridge import CvBridge, CvBridgeError
from message_filters import Subscriber, TimeSynchronizer
import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import Image

NODE_NAME = 'undistortion_comparison'
DEFAULT_RAW_TOPIC = '/usb_cam/image_raw'
DEFAULT_UNDISTORTED_TOPIC = '/image_undistorted'
DEFAULT_OUTPUT_FILE = 'comparacion_distorsion.png'
# Al arrancar, la cámara (o el bag) puede tardar en estabilizar la exposición: se descartan
# unas cuantas parejas antes de guardar.
DEFAULT_PAIRS_TO_SKIP = 30
IMAGE_ENCODING = 'bgr8'
QUEUE_SIZE = 10
# Rótulos y línea de separación, para que la comparación se entienda sin explicación.
LABEL_ORIGIN = (10, 30)
LABEL_FONT_SCALE = 0.8
LABEL_THICKNESS = 2
LABEL_COLOR = (0, 255, 255)
SEPARATOR_COLOR = (255, 255, 255)
SEPARATOR_WIDTH = 2


class UndistortionComparison(Node):
    """
    Empareja la imagen original con su versión corregida y guarda las dos juntas.

    image_undistorter copia la cabecera de la imagen original en la corregida, así que las
    dos tienen exactamente la misma marca de tiempo y se pueden emparejar con un
    TimeSynchronizer exacto. Guarda una sola comparación y termina.
    """

    def __init__(self) -> None:
        """Lee los parámetros y se suscribe a los dos topics sincronizados."""
        super().__init__(NODE_NAME)

        self.declare_parameter('raw_topic', DEFAULT_RAW_TOPIC)
        self.declare_parameter('undistorted_topic', DEFAULT_UNDISTORTED_TOPIC)
        self.declare_parameter('output_file', DEFAULT_OUTPUT_FILE)
        self.declare_parameter('pairs_to_skip', DEFAULT_PAIRS_TO_SKIP)

        raw_topic: str = self.get_parameter('raw_topic').get_parameter_value().string_value
        undistorted_topic: str = (
            self.get_parameter('undistorted_topic').get_parameter_value().string_value)
        self._output_file = Path(
            self.get_parameter('output_file').get_parameter_value().string_value)
        self._pairs_to_skip: int = (
            self.get_parameter('pairs_to_skip').get_parameter_value().integer_value)

        self._bridge = CvBridge()
        self._pairs_received = 0
        self.finished = False

        self._synchronizer = TimeSynchronizer(
            [Subscriber(self, Image, raw_topic), Subscriber(self, Image, undistorted_topic)],
            QUEUE_SIZE)
        self._synchronizer.registerCallback(self._on_pair)

        self.get_logger().info(
            f'Esperando parejas de {raw_topic} y {undistorted_topic}; '
            f'se guardará en {self._output_file.resolve()}')

    def _on_pair(self, raw: Image, undistorted: Image) -> None:
        """
        Guarda la comparación cuando llega la pareja elegida.

        Parameters
        ----------
        raw : Image
            Imagen original.
        undistorted : Image
            Imagen corregida con la misma marca de tiempo.

        """
        if self.finished:
            return
        self._pairs_received += 1
        if self._pairs_received <= self._pairs_to_skip:
            return

        try:
            raw_frame = self._bridge.imgmsg_to_cv2(raw, desired_encoding=IMAGE_ENCODING)
            undistorted_frame = self._bridge.imgmsg_to_cv2(
                undistorted, desired_encoding=IMAGE_ENCODING)
        except CvBridgeError as error:
            self.get_logger().error(f'No se pudo convertir la imagen con cv_bridge: {error}')
            return

        comparison = self._build_side_by_side(raw_frame, undistorted_frame)
        self._output_file.parent.mkdir(parents=True, exist_ok=True)
        if not cv2.imwrite(str(self._output_file), comparison):
            self.get_logger().error(f'No se pudo escribir {self._output_file}')
            return

        self.get_logger().info(f'Comparación guardada en {self._output_file.resolve()}')
        self.finished = True

    @staticmethod
    def _build_side_by_side(raw_frame: np.ndarray, undistorted_frame: np.ndarray) -> np.ndarray:
        """
        Junta las dos imágenes en horizontal, con un rótulo y una línea de separación.

        Parameters
        ----------
        raw_frame : np.ndarray
            Imagen original en BGR.
        undistorted_frame : np.ndarray
            Imagen corregida en BGR, del mismo tamaño.

        Returns
        -------
        np.ndarray
            Imagen con la original a la izquierda y la corregida a la derecha.

        """
        labelled = []
        for frame, label in ((raw_frame, 'Original'), (undistorted_frame, 'Corregida')):
            frame = frame.copy()
            cv2.putText(frame, label, LABEL_ORIGIN, cv2.FONT_HERSHEY_SIMPLEX,
                        LABEL_FONT_SCALE, LABEL_COLOR, LABEL_THICKNESS)
            labelled.append(frame)

        height = raw_frame.shape[0]
        separator = np.full((height, SEPARATOR_WIDTH, 3), SEPARATOR_COLOR, dtype=np.uint8)
        return cv2.hconcat([labelled[0], separator, labelled[1]])


def main(args: list[str] | None = None) -> None:
    """
    Arranca el nodo y termina en cuanto ha guardado la comparación.

    Parameters
    ----------
    args : list[str] | None
        Argumentos de línea de comandos para rclpy.

    """
    rclpy.init(args=args)
    node = UndistortionComparison()
    try:
        while rclpy.ok() and not node.finished:
            rclpy.spin_once(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
