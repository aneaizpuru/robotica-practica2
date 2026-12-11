"""
Lanza el calibrador de camera_calibration sobre la imagen de la cámara.

La cámara tiene que estar publicando antes (publicar_camara.launch.py). Uso:

    ros2 launch practica2_camera calibrar_camara.launch.py board_size:=8x6 square_size:=0.017

board_size son las esquinas interiores del tablero (columnas x filas), no los cuadrados, y
square_size es el lado de un cuadrado en metros. Al pulsar SAVE, el calibrador deja
/tmp/calibrationdata.tar.gz; el ost.yaml de dentro se copia a config/camera_calibration.yaml.
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

# Nombre fijo con el que cameracalibrator busca el servicio de la cámara. Se remapea al
# servicio real de usb_cam.
CALIBRATOR_SERVICE = 'camera/set_camera_info'
# usb_cam ofrece el servicio como privado del nodo (~/set_camera_info), así que su nombre lleva
# el espacio de nombres y el nombre del nodo: /usb_cam/usb_cam/set_camera_info.
DEFAULT_CAMERA_SERVICE = '/usb_cam/usb_cam/set_camera_info'


def generate_launch_description() -> LaunchDescription:
    """
    Crea el lanzamiento del nodo cameracalibrator.

    Returns
    -------
    LaunchDescription
        Argumentos del tablero, del topic y del servicio, y el nodo del calibrador.

    """
    board_size = LaunchConfiguration('board_size')
    square_size = LaunchConfiguration('square_size')
    image_topic = LaunchConfiguration('image_topic')
    camera_service = LaunchConfiguration('camera_service')

    calibrator = Node(
        package='camera_calibration',
        executable='cameracalibrator',
        name='cameracalibrator',
        output='screen',
        # Sin --no-service-check, el calibrador se cierra al arrancar si no encuentra el
        # servicio en un segundo, por ejemplo al calibrar desde un bag. El servicio solo hace
        # falta para COMMIT; SAVE guarda la calibración en un fichero igualmente.
        arguments=['--size', board_size, '--square', square_size, '--no-service-check'],
        remappings=[
            ('image', image_topic),
            (CALIBRATOR_SERVICE, camera_service),
        ],
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'board_size', default_value='8x6',
            description='Esquinas interiores del tablero, columnas x filas'),
        DeclareLaunchArgument(
            'square_size', default_value='0.017',
            description='Lado de un cuadrado del tablero, en metros (el impreso mide 17 mm)'),
        DeclareLaunchArgument(
            'image_topic', default_value='/usb_cam/image_raw',
            description='Topic con la imagen sin corregir'),
        DeclareLaunchArgument(
            'camera_service', default_value=DEFAULT_CAMERA_SERVICE,
            description='Servicio set_camera_info de la cámara, que usa el botón COMMIT'),
        calibrator,
    ])
