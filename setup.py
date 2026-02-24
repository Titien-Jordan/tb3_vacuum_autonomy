from setuptools import find_packages, setup

package_name = 'tb3_vacuum_autonomy'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
        ['resource/tb3_vacuum_autonomy']),
    ('share/tb3_vacuum_autonomy', ['package.xml']),
    ('share/tb3_vacuum_autonomy/launch', ['launch/vacuum.launch.py']),
    ('share/tb3_vacuum_autonomy/config', [
        'config/rooms.yaml',
        'config/cleaning_waypoints.yaml',
    ]),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='titien',
    maintainer_email='tkohl042@uottawa.ca',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
'vacuum_server = tb3_vacuum_autonomy.vacuum_server:main',
        ],
    },
)
