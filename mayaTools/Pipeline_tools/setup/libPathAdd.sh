lib_path=/Users/chayan/Others/MayaTools/Pipeline_tools/

lib_names[0]="libpyside2.2.0.0"


for lib_name in ${lib_names[*]}
do
    for lib_name1 in ${lib_names[*]}
    do
         install_name_tool -change ${lib_name1}.dylib ${lib_path}${lib_name1}.dylib ${lib_path}${lib_name}.dylib
         echo install_name_tool -change ${lib_name1}.dylib ${lib_path}${lib_name1}.dylib /Users/chayan/Others/MayaTools/Pipeline_tools/PySide2/QtCore.so
         sudo install_name_tool -change ${lib_name1}.dylib ${lib_path}${lib_name1}.dylib /Users/chayan/Others/MayaTools/Pipeline_tools/PySide2/QtCore.so
    done
done

