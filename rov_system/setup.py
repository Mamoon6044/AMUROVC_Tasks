from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'rov_system'

setup(
    name=package_name,
    version='0.0.0',
    
    packages=[package_name, package_name + '.modules'],
    
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='mamoon',
    maintainer_email='mamoongo21@gmail.com',
    description='ROV Control System',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'bridge = rov_system.bridge_node:main',
            'vision = rov_system.vision_node:main',
            'qr = rov_system.qr_node:main',
            'dashboard = rov_system.dashboard_node:main',
        ],
    },
)