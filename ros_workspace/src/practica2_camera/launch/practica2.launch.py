"""
Lanza la práctica completa: la cámara, la corrección de la distorsión y la captura de imágenes.

Uso:

    ros2 launch practica2_camera practica2.launch.py

Para guardar además las 10 imágenes distintas:

    ros2 launch practica2_camera practica2.launch.py capture_images:=true
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

PACKAGE_NAME = 'practica2_camera'
DEFAULT_VIDEO_DEVICE = '/dev/video0'


def _include_launch(
        file_name: str,
        arguments: dict[str, LaunchConfiguration] | None = None) -> IncludeLaunchDescription:
    """
    Incluye otro fichero launch de este paquete.

    Parameters
    ----------
    file_name : str
        Nombre del fichero dentro de la carpeta launch.
    arguments : dict[str, LaunchConfiguration] | None
        Argumentos que se le pasan.

    Returns
    -------
    IncludeLaunchDescription
        Acción que lanza ese fichero.

    """
    launch_path = PathJoinSubstitution([FindPackageShare(PACKAGE_NAME), 'launch', file_name])
    return IncludeLaunchDescription(
        PythonLaunchDescriptionSource(launch_path),
        launch_arguments=(arguments or {}).items(),
    )


def generate_launch_description() -> LaunchDescription:
    """
    Crea el lanzamiento conjunto de todos los nodos de la práctica.

    Returns
    -------
    LaunchDescription
        La cámara y la corrección con sus visores y, si se pide, el nodo que captura imágenes.

    """
    # Se reutilizan los launch de cada tarea para no repetir aquí su configuración.
    camera = _include_launch(
        'publicar_camara.launch.py', {'video_device': LaunchConfiguration('video_device')})
    undistorter = _include_launch('corregir_distorsion.launch.py')

    # Es opcional porque cada captura sustituye a las imágenes de la anterior.
    ingestor = Node(
        package=PACKAGE_NAME,
        executable='image_ingestor',
        name='image_ingestor',
        output='screen',
        condition=IfCondition(LaunchConfiguration('capture_images')),
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'video_device', default_value=DEFAULT_VIDEO_DEVICE,
            description='Dispositivo de vídeo de la cámara'),
        DeclareLaunchArgument(
            'capture_images', default_value='false',
            description='true para guardar 10 imágenes distintas'),
        camera,
        undistorter,
        ingestor,
    ])
