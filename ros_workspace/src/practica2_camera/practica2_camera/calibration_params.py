"""Lectura de los parámetros intrínsecos que genera el paquete camera_calibration."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import yaml

# Modelos que OpenCV corrige con undistort/initUndistortRectifyMap. El modelo 'equidistant'
# (ojo de pez) necesita las funciones de cv2.fisheye y no lo admitimos.
SUPPORTED_DISTORTION_MODELS: tuple[str, ...] = ('plumb_bob', 'rational_polynomial')
CAMERA_MATRIX_SHAPE: tuple[int, int] = (3, 3)


@dataclass(frozen=True)
class CalibrationParameters:
    """
    Parámetros intrínsecos de una cámara calibrada.

    Attributes
    ----------
    image_width : int
        Ancho en píxeles de las imágenes con las que se calibró.
    image_height : int
        Alto en píxeles de las imágenes con las que se calibró.
    camera_matrix : np.ndarray
        Matriz K de 3x3 con las distancias focales y el punto principal.
    distortion_coefficients : np.ndarray
        Vector D con los coeficientes de distorsión, en el orden de OpenCV.
    distortion_model : str
        Nombre del modelo de distorsión, por ejemplo 'plumb_bob'.

    """

    image_width: int
    image_height: int
    camera_matrix: np.ndarray
    distortion_coefficients: np.ndarray
    distortion_model: str

    @property
    def image_size(self) -> tuple[int, int]:
        """
        Devuelve el tamaño de imagen como (ancho, alto).

        Es el orden que esperan las funciones de OpenCV, al revés que el shape de NumPy.

        Returns
        -------
        tuple[int, int]
            Ancho y alto en píxeles.

        """
        return (self.image_width, self.image_height)

    @classmethod
    def from_yaml(cls, yaml_path: str | Path) -> 'CalibrationParameters':
        """
        Lee el fichero ost.yaml que guarda cameracalibrator al pulsar SAVE.

        Parameters
        ----------
        yaml_path : str | Path
            Ruta al fichero YAML de calibración.

        Returns
        -------
        CalibrationParameters
            Parámetros leídos y validados.

        Raises
        ------
        FileNotFoundError
            Si el fichero no existe.
        ValueError
            Si falta algún campo, el modelo de distorsión no se admite o la matriz K no es 3x3.

        """
        path = Path(yaml_path)
        if not path.is_file():
            raise FileNotFoundError(f'No existe el fichero de calibración: {path}')

        with path.open(encoding='utf-8') as calibration_file:
            content: dict[str, Any] = yaml.safe_load(calibration_file)

        try:
            distortion_model = str(content['distortion_model'])
            camera_matrix = cls._read_matrix(content['camera_matrix'])
            # D se guarda como matriz 1xN; OpenCV lo acepta igual como vector plano.
            distortion_coefficients = cls._read_matrix(content['distortion_coefficients']).ravel()
            image_width = int(content['image_width'])
            image_height = int(content['image_height'])
        except (KeyError, TypeError) as error:
            raise ValueError(f'Fichero de calibración incompleto ({path}): {error}') from error

        if distortion_model not in SUPPORTED_DISTORTION_MODELS:
            raise ValueError(
                f'Modelo de distorsión no admitido: {distortion_model}. '
                f'Se admiten: {", ".join(SUPPORTED_DISTORTION_MODELS)}')
        if camera_matrix.shape != CAMERA_MATRIX_SHAPE:
            raise ValueError(f'La matriz K debe ser 3x3 y es {camera_matrix.shape}')

        return cls(
            image_width=image_width,
            image_height=image_height,
            camera_matrix=camera_matrix,
            distortion_coefficients=distortion_coefficients,
            distortion_model=distortion_model,
        )

    @staticmethod
    def _read_matrix(matrix_node: dict[str, Any]) -> np.ndarray:
        """
        Convierte una matriz del YAML de camera_calibration en un array de NumPy.

        El calibrador guarda cada matriz como 'rows', 'cols' y 'data', con los datos en un
        único vector ordenado por filas.

        Parameters
        ----------
        matrix_node : dict[str, Any]
            Nodo del YAML con las claves 'rows', 'cols' y 'data'.

        Returns
        -------
        np.ndarray
            Matriz de tamaño rows x cols en float64.

        """
        return np.array(matrix_node['data'], dtype=np.float64).reshape(
            matrix_node['rows'], matrix_node['cols'])
