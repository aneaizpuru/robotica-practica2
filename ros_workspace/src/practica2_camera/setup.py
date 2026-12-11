from glob import glob
import os

from setuptools import find_packages, setup

package_name = 'practica2_camera'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Launch y configuración (cámara, calibración) se instalan en share/ para que
        # ros2 launch y get_package_share_directory los encuentren.
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Keltse Santisteban',
    maintainer_email='santistebankeltse@gmail.com',
    description='Práctica 2: publicación, ingesta y calibración de imágenes con ROS 2',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'image_ingestor = practica2_camera.image_ingestor:main',
            'image_undistorter = practica2_camera.image_undistorter:main',
            'undistortion_comparison = practica2_camera.undistortion_comparison:main',
        ],
    },
)
