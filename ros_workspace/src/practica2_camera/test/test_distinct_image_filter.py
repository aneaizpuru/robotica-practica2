"""Pruebas del filtro de imágenes distintas."""

import numpy as np
from practica2_camera.distinct_image_filter import DistinctImageFilter

THRESHOLD = 3.0
IMAGE_SHAPE = (48, 64, 3)


def _uniform_image(level: int) -> np.ndarray:
    """Crea una imagen BGR con todos los píxeles al mismo nivel."""
    return np.full(IMAGE_SHAPE, level, dtype=np.uint8)


def test_first_image_is_accepted() -> None:
    """La primera imagen siempre se acepta."""
    assert DistinctImageFilter(THRESHOLD).accept(_uniform_image(100))


def test_noise_below_threshold_is_rejected() -> None:
    """Una diferencia menor que el umbral, como la del ruido, se descarta."""
    image_filter = DistinctImageFilter(THRESHOLD)
    image_filter.accept(_uniform_image(100))
    assert not image_filter.accept(_uniform_image(102))


def test_darker_image_is_accepted() -> None:
    """Una imagen más oscura es distinta: la resta no debe desbordar ni perder el signo."""
    image_filter = DistinctImageFilter(THRESHOLD)
    image_filter.accept(_uniform_image(100))
    assert image_filter.accept(_uniform_image(90))


def test_image_repeating_an_old_one_is_rejected() -> None:
    """Se descarta una imagen que repite una anterior aunque no sea la última."""
    image_filter = DistinctImageFilter(THRESHOLD)
    image_filter.accept(_uniform_image(100))
    image_filter.accept(_uniform_image(150))
    assert not image_filter.accept(_uniform_image(100))
