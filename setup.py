import os
from setuptools import setup
from glob import glob

package_name = 'ras598_sim'

data_files = [
    # 1. Standard package files
    ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
    ('share/' + package_name, ['package.xml']),
]

# 2. Helper to recursively grab every file in a directory
def package_files(data_files, directory_list):
    paths_dict = {}
    for directory in directory_list:
        for (path, directories, filenames) in os.walk(directory):
            for filename in filenames:
                file_path = os.path.join(path, filename)
                install_path = os.path.join('share', package_name, path)
                if install_path in paths_dict:
                    paths_dict[install_path].append(file_path)
                else:
                    paths_dict[install_path] = [file_path]
    
    for key in paths_dict:
        data_files.append((key, paths_dict[key]))
    
    return data_files

# 3. Call the helper for your specific folders
data_files = package_files(data_files, ['config', 'gui', 'launch', 'worlds'])

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=data_files,   # <--- Pass the generated list here
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Eva',
    maintainer_email='eva@todo.todo',
    description='Package description',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'undock_robot = ras598_sim.undock_robot:main',
        ],
    },
)