"""Criterio para decidir si una imagen es distinta de las que ya se han aceptado."""

import cv2
import numpy as np


class DistinctImageFilter:
    """
    Filtro que solo acepta imágenes distintas de todas las aceptadas antes.

    Comparar si dos imágenes son idénticas no sirve: el ruido del sensor cambia los píxeles
    aunque la escena esté quieta. Por eso se usa la diferencia media en escala de grises y se
    exige que supere un umbral mayor que el ruido.
    """

    def __init__(self, difference_threshold: float) -> None:
        """
        Prepara el filtro sin ninguna imagen aceptada.

        Parameters
        ----------
        difference_threshold : float
            Diferencia media mínima, en niveles de gris (0-255), para considerar distintas
            dos imágenes.

        """
        self._difference_threshold = difference_threshold
        self._accepted_gray_images: list[np.ndarray] = []

    def accept(self, image: np.ndarray) -> bool:
        """
        Acepta la imagen si es distinta de todas las anteriores.

        Parameters
        ----------
        image : np.ndarray
            Imagen en formato BGR.

        Returns
        -------
        bool
            True si la imagen se ha aceptado; False si se parece demasiado a alguna anterior.

        """
        gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        # No basta con compararla con la última: si algo se mueve y vuelve a su sitio, la
        # imagen sería distinta de la última pero repetiría una más antigua.
        for accepted_image in self._accepted_gray_images:
            if self._mean_difference(gray_image, accepted_image) <= self._difference_threshold:
                return False
        self._accepted_gray_images.append(gray_image)
        return True

    @staticmethod
    def _mean_difference(first_image: np.ndarray, second_image: np.ndarray) -> float:
        """
        Calcula la diferencia media en valor absoluto entre dos imágenes en gris.

        Parameters
        ----------
        first_image : np.ndarray
            Primera imagen en escala de grises.
        second_image : np.ndarray
            Segunda imagen, del mismo tamaño.

        Returns
        -------
        float
            Diferencia media por píxel, entre 0 y 255.

        """
        # Los píxeles son uint8: una resta normal daría la vuelta por debajo de 0 (3 - 5 = 254).
        return float(cv2.absdiff(first_image, second_image).mean())
