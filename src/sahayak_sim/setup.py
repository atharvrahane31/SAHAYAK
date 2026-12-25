import os
from glob import glob
from setuptools import setup, find_packages

package_name = 'sahayak_sim'

# Files to install with the ROS 2 package
data_files = [
    (
        'share/ament_index/resource_index/packages',
        ['resource/' + package_name]
    ),
    (
        'share/' + package_name,
        ['package.xml']
    ),
]

# Include all simulation resources inside the package
folders = [
    'config',
    'launch',
    'meshes',
    'models',
    'urdf',
    'rviz',
    'worlds',
]

for folder in folders:
    for path in glob(os.path.join(folder, '**', '*'), recursive=True):
        if os.path.isfile(path):
            install_path = os.path.join(
                'share',
                package_name,
                os.path.dirname(path)
            )

            data_files.append((install_path, [path]))


setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=data_files,
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='atharv',
    maintainer_email='maintainer@example.com',
    description='Sahayak robot simulation package',
    license='TODO',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
		'gazebo_joint_state_bridge = sahayak_sim.gazebo_joint_state_bridge:main',],
    },
)
