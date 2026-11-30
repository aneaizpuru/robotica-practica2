"""
Lanza el calibrador de camera_calibration sobre la imagen de la cámara.

La cámara tiene que estar publicando antes (launch de usb_cam). Uso:

    ros2 launch practica2_camera calibrar_camara.launch.py board_size:=8x6 square_size:=0.025

board_size son las esquinas interiores del tablero (columnas x filas), no los cuadrados, y
square_size es el lado de un cuadrado en metros. Al pulsar SAVE, el calibrador deja
/tmp/calibrationdata.tar.gz; el ost.yaml de dentro se copia a config/camera_calibration.yaml.
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    """
    Crea el lanzamiento del nodo cameracalibrator.

    Returns
    -------
    LaunchDescription
        Argumentos del tablero y del topic, y el nodo del calibrador.

    """
    board_size = LaunchConfiguration('board_size')
    square_size = LaunchConfiguration('square_size')
    image_topic = LaunchConfiguration('image_topic')
    camera_namespace = LaunchConfiguration('camera_namespace')

    calibrator = Node(
        package='camera_calibration',
        executable='cameracalibrator',
        name='cameracalibrator',
        output='screen',
        arguments=['--size', board_size, '--square', square_size],
        remappings=[('image', image_topic)],
        # Con 'camera' apunta al servicio set_camera_info de usb_cam al pulsar COMMIT.
        parameters=[{'camera': camera_namespace}],
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'board_size', default_value='8x6',
            description='Esquinas interiores del tablero, columnas x filas'),
        DeclareLaunchArgument(
            'square_size', default_value='0.025',
            description='Lado de un cuadrado del tablero, en metros'),
        DeclareLaunchArgument(
            'image_topic', default_value='/usb_cam/image_raw',
            description='Topic con la imagen sin corregir'),
        DeclareLaunchArgument(
            'camera_namespace', default_value='/usb_cam',
            description='Espacio de nombres del nodo de la cámara'),
        calibrator,
    ])
