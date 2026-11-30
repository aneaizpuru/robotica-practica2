"""Pruebas de la lectura del YAML de calibración."""

from pathlib import Path

import numpy as np
from practica2_camera.calibration_params import CalibrationParameters
import pytest

# Mismo formato que el ost.yaml que guarda cameracalibrator, con valores inventados.
VALID_CALIBRATION_YAML = """\
image_width: 640
image_height: 480
camera_name: usb_cam
camera_matrix:
  rows: 3
  cols: 3
  data: [600.0, 0.0, 320.0, 0.0, 600.0, 240.0, 0.0, 0.0, 1.0]
distortion_model: plumb_bob
distortion_coefficients:
  rows: 1
  cols: 5
  data: [0.1, -0.2, 0.001, 0.002, 0.0]
rectification_matrix:
  rows: 3
  cols: 3
  data: [1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0]
projection_matrix:
  rows: 3
  cols: 4
  data: [600.0, 0.0, 320.0, 0.0, 0.0, 600.0, 240.0, 0.0, 0.0, 0.0, 1.0, 0.0]
"""


def _write_calibration(folder: Path, content: str) -> Path:
    """Guarda un YAML de calibración en una carpeta temporal y devuelve su ruta."""
    path = folder / 'calibration.yaml'
    path.write_text(content, encoding='utf-8')
    return path


def test_reads_valid_calibration(tmp_path: Path) -> None:
    """Un ost.yaml correcto se lee con K de 3x3, D de 5 elementos y tamaño (ancho, alto)."""
    calibration = CalibrationParameters.from_yaml(
        _write_calibration(tmp_path, VALID_CALIBRATION_YAML))

    assert calibration.image_size == (640, 480)
    assert calibration.camera_matrix.shape == (3, 3)
    assert calibration.camera_matrix[0, 2] == pytest.approx(320.0)
    np.testing.assert_allclose(
        calibration.distortion_coefficients, [0.1, -0.2, 0.001, 0.002, 0.0])
    assert calibration.distortion_model == 'plumb_bob'


def test_missing_file_raises(tmp_path: Path) -> None:
    """Si el fichero no existe se avisa con FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        CalibrationParameters.from_yaml(tmp_path / 'no_existe.yaml')


def test_unsupported_model_raises(tmp_path: Path) -> None:
    """El modelo de ojo de pez no se admite porque necesita cv2.fisheye."""
    content = VALID_CALIBRATION_YAML.replace('plumb_bob', 'equidistant')
    with pytest.raises(ValueError, match='no admitido'):
        CalibrationParameters.from_yaml(_write_calibration(tmp_path, content))


def test_missing_field_raises(tmp_path: Path) -> None:
    """Si falta un campo obligatorio se avisa con ValueError."""
    content = VALID_CALIBRATION_YAML.replace('image_width: 640\n', '')
    with pytest.raises(ValueError, match='incompleto'):
        CalibrationParameters.from_yaml(_write_calibration(tmp_path, content))
