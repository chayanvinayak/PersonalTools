#!/bin/bash
# Author : Chayan Goswami
# Contact : chayan.goswami@disney.com
# This script sets up some tools and libraries that are required to run Tech-art tools

#Install pip
userName=$(whoami)

# Install Qt
read -p "Install Qt (y/n)?" CONT
if [ "$CONT" == "y" ]; then
	brew install qt
	sudo chown -R $userName:admin /usr/local/lib
	sudo chown -R $userName:admin /usr/local/bin
	sudo brew link qt
else
  echo "Exiting";
fi

# Install Yolk
read -p "Continue (y/n)?" CONT
if [ "$CONT" == "y" ]; then
	sudo pip install yolk
else
  echo "Exiting";
fi

# Install cmake
read -p "Install Cmake (y/n)?" CONT
if [ "$CONT" == "y" ]; then
	sudo brew install cmake 
else
  echo "Skipping Cmake";
fi

read -p "Install Pyside (y/n)?" CONT
if [ "$CONT" == "y" ]; then
	cd /Users/$userName/src/starts-tools/tools/PySide-1.2.2
	# uninstall if any other version is already installed
	sudo pip uninstall PySide
	# build pyside with qmake and cmake
	sudo python setup.py build --qmake=/usr/local/Cellar/qt/$(ls /usr/local/Cellar/qt)/bin/qmake --cmake=/usr/local/Cellar/cmake/$(ls /usr/local/Cellar/cmake)/bin/cmake
	sudo python setup.py bdist_wheel --qmake=/usr/local/Cellar/qt/$(ls /usr/local/Cellar/qt)/bin/qmake --cmake=/usr/local/Cellar/cmake/$(ls /usr/local/Cellar/cmake)/bin/cmake

	# Install built pyside
	sudo pip install /Users/$userName/src/starts-tools/tools/PySide-1.2.2/dist/PySide-1.2.2-cp27-none-macosx_10_10_intel.whl
	sudo python /Users/$userName/src/starts-tools/tools/PySide-1.2.2/build/scripts-2.7/pyside_postinstall.py -install
else
  echo "Skipping Pyside";
fi