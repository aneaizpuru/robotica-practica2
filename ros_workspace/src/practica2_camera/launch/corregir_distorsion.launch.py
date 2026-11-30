"""
Lanza la corrección de la distorsión y un visor con la imagen corregida.

La cámara tiene que estar publicando antes (launch de usb_cam). Uso:

    ros2 launch practica2_camera corregir_distorsion.launch.py

Sin argumentos usa config/camera_calibration.yaml del paquete instalado.
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description() -> LaunchDescription:
    """
    Crea el lanzamiento de image_undistorter y de rqt_image_view.

    Returns
    -------
    LaunchDescription
        Argumentos de la corrección, el nodo que corrige y el visor.

    """
    calibration_file = LaunchConfiguration('calibration_file')
    input_topic = LaunchConfiguration('input_topic')
    output_topic = LaunchConfiguration('output_topic')
    alpha = LaunchConfiguration('alpha')

    undistorter = Node(
        package='practica2_camera',
        executable='image_undistorter',
        name='image_undistorter',
        output='screen',
        parameters=[{
            'calibration_file': calibration_file,
            'input_topic': input_topic,
            'output_topic': output_topic,
            # Sin ParameterValue, un '0' o un '1' llegaría como entero y el nodo espera float.
            'alpha': ParameterValue(alpha, value_type=float),
        }],
    )

    viewer = Node(
        package='rqt_image_view',
        executable='rqt_image_view',
        name='visor_corregida',
        output='screen',
        arguments=[output_topic],
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'calibration_file', default_value='',
            description='YAML de calibración; vacío para usar el de config/ del paquete'),
        DeclareLaunchArgument(
            'input_topic', default_value='/usb_cam/image_raw',
            description='Topic con la imagen sin corregir'),
        DeclareLaunchArgument(
            'output_topic', default_value='/image_undistorted',
            description='Topic donde se publica la imagen corregida'),
        DeclareLaunchArgument(
            'alpha', default_value='0.0',
            description='0 recorta los bordes negros, 1 conserva todos los píxeles'),
        undistorter,
        viewer,
    ])
