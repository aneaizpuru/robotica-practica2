"""
Publica las imágenes de la cámara con usb_cam y las muestra en un visor.

Uso:

    ros2 launch practica2_camera publicar_camara.launch.py video_device:=/dev/video0

La imagen se publica en /usb_cam/image_raw con la configuración de config/usb_cam.yaml.
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

PACKAGE_NAME = 'practica2_camera'
# usb_cam publica en el nombre relativo 'image_raw', así que el espacio de nombres es lo que
# convierte el topic en /usb_cam/image_raw, el que esperan los demás nodos de la práctica.
CAMERA_NAMESPACE = 'usb_cam'
IMAGE_TOPIC = f'/{CAMERA_NAMESPACE}/image_raw'
DEFAULT_VIDEO_DEVICE = '/dev/video0'


def generate_launch_description() -> LaunchDescription:
    """
    Crea el lanzamiento de usb_cam y de rqt_image_view.

    Returns
    -------
    LaunchDescription
        Argumento con el dispositivo de vídeo, el nodo de la cámara y el visor.

    """
    camera_config = PathJoinSubstitution(
        [FindPackageShare(PACKAGE_NAME), 'config', 'usb_cam.yaml'])

    camera = Node(
        package='usb_cam',
        executable='usb_cam_node_exe',
        name='usb_cam',
        namespace=CAMERA_NAMESPACE,
        output='screen',
        parameters=[
            camera_config,
            {'video_device': LaunchConfiguration('video_device')},
        ],
    )

    viewer = Node(
        package='rqt_image_view',
        executable='rqt_image_view',
        name='visor_camara',
        output='screen',
        arguments=[IMAGE_TOPIC],
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'video_device', default_value=DEFAULT_VIDEO_DEVICE,
            description='Dispositivo de vídeo de la cámara'),
        camera,
        viewer,
    ])
