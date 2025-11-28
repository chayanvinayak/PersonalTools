import sys
import os
try:
    from PySide2.QtCore import QtCore, QtWidgets
except:
    from PySide6 import QtCore, QtWidgets
import maya.cmds as cmds
import maya.OpenMayaUI as omui
import maya.OpenMaya as om
try:
    from shiboken2 import wrapInstance
except:
    from shiboken6 import wrapInstance

class BlendShapeUI(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super(BlendShapeUI, self).__init__(parent)

        # Window setup
        self.setWindowTitle("Takhdin Tv")
        self.setGeometry(300, 300, 400, 500)
        self.setFixedSize(400, 500)
        self.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.WindowStaysOnTopHint | QtCore.Qt.WindowCloseButtonHint)

        # Apply rounded corners to the main window
        self.setStyleSheet("""
            QDialog {
                border: 2px solid gray;
                border-radius: 15px;
                background-color: lightgray;
            }

            /* GroupBox styling */
            QGroupBox {
                font-weight: bold;
                color: black;
                border: 1px solid gray;
                border-radius: 5px;
                margin-top: 10px; /* Space for the title */
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 3px;
                color: black;
            }
        """)

        # Main layout
        main_layout = QtWidgets.QVBoxLayout(self)

        # Section 1: Process ZBrush exported blendshapes
        section1 = QtWidgets.QGroupBox("Process Zbrush exported blendshapes")
        section1_layout = QtWidgets.QVBoxLayout(section1)

        self.blendshape_path_box = QtWidgets.QLineEdit(self)
        self.blendshape_path_box.setFixedHeight(30)
        textbox_style ="""
            QLineEdit {
                background-color: white;
                color: black;
                border: 1px solid gray;
                border-radius: 5px;
            }
        """
        self.blendshape_path_box.setStyleSheet(textbox_style)
        self.blendshape_path_box.setPlaceholderText("Blendshape path")

        browse_button = QtWidgets.QPushButton("Browse", self)
        process_button = QtWidgets.QPushButton("Process .obj", self)

        # Apply rounded corners to buttons and fix background
        button_style = """
            QPushButton {
                border-radius: 10px;
                background-color: #404040;
                color: white;
                padding: 6px;
            }
            QPushButton:pressed {
                background-color: #606060;
            }
        """

        checkbox_style = """
            QCheckBox {
                color: black;  /* Set the label text color */
            }
        """

        browse_button.setStyleSheet(button_style)
        process_button.setStyleSheet(button_style)

        browse_button.clicked.connect(self.browse_folder)
        process_button.clicked.connect(self.process_obj)

        button_layout1 = QtWidgets.QHBoxLayout()
        button_layout1.addWidget(browse_button)
        button_layout1.addWidget(process_button)
        button_layout1.setContentsMargins(0, 0, 0, 0)  # To remove extra space

        section1_layout.addWidget(self.blendshape_path_box)
        section1_layout.addLayout(button_layout1)
        main_layout.addWidget(section1)

        # Section 2: Create Model File
        section2 = QtWidgets.QGroupBox("Create Model File")
        section2_layout = QtWidgets.QVBoxLayout(section2)
        
        import_update_button = QtWidgets.QPushButton("Import/Update Blendshapes", self)
        import_update_button.setStyleSheet(button_style)
        import_update_button.clicked.connect(self.import_update_blendshapes)

        section2_layout.addWidget(import_update_button)
        main_layout.addWidget(section2)

        # Section 3: Create Rig File 1
        section3 = QtWidgets.QGroupBox("Create Rig File")
        section3_layout = QtWidgets.QVBoxLayout(section3)

        template_button1 = QtWidgets.QPushButton("Template button", self)
        template_button1.setStyleSheet(button_style)
        template_button1.clicked.connect(self.create_rig_file1)

        section3_layout.addWidget(template_button1)
        main_layout.addWidget(section3)

        # Section 4: Create Anim File 2
        section4 = QtWidgets.QGroupBox("Prepare Rokoko MoCap Anim File")
        section4_layout = QtWidgets.QVBoxLayout(section4)

        template_button2 = QtWidgets.QPushButton("Template button", self)
        template_button2.setStyleSheet(button_style)
        template_button2.clicked.connect(self.create_rig_file2)
       
        # Create buttons
        self.normalize_to_180 = QtWidgets.QPushButton("Normalize rotation between 180 to -180", self)
        self.normalize_to_180.setStyleSheet(button_style)
        self.normalize_to_180.setToolTip("This normalizes rotation to fix joint flipping issue")
        self.normalize_to_180.clicked.connect(self.normalize_selected_joint_rotations) 

        # self.normalize_to_360 = QtWidgets.QPushButton("Normalize rotation between 360 to -360", self)
        # self.normalize_to_360.setStyleSheet(button_style)
        # self.normalize_to_360.setToolTip("This normalizes rotation to fix joint flipping issue")
        # self.normalize_to_360.clicked.connect(self.normalize_selected_joint_rotations) 

        self.checkbox = QtWidgets.QCheckBox("Set -180 to 180", self)        
        self.checkbox.setStyleSheet(checkbox_style)
        self.checkbox.setToolTip("If checked set -180 rotation to 180 else sets 180 rotation to -180")

        button1_layout = QtWidgets.QHBoxLayout()
        button1_layout.addWidget(self.normalize_to_180)
        #button1_layout.addWidget(self.normalize_to_360)
        button1_layout.addWidget(self.checkbox)

        self.button2 = QtWidgets.QPushButton("Scale keyframes/animation", self)
        self.button2.setStyleSheet(button_style)
        self.button2.setToolTip("This scales keyframe range to half or double if mocap is recorded with scaled/slowed down audio")
        #self.button3 = QtWidgets.QPushButton("Run Function 3", self)
        self.button2.clicked.connect(self.scale_keyframes) 

        # Create a dropdown (ComboBox) next to the second button
        self.dropdown = QtWidgets.QComboBox(self)
        self.dropdown.addItems(["Double length (200%)", "Half length (50%)"])
        self.dropdown.setStyleSheet(textbox_style)

        # Create layout and add widgets
        layout = QtWidgets.QVBoxLayout(self)

        # Layout for the second button and dropdown
        button2_layout = QtWidgets.QHBoxLayout()
        button2_layout.addWidget(self.button2)
        button2_layout.addWidget(self.dropdown)
        
        # Frame offset buttons
        # Create left arrow button
        self.left_button = QtWidgets.QPushButton("←")
        self.left_button.setStyleSheet(button_style)
        self.left_button.setToolTip("Offset frames negatively")
        self.left_button.clicked.connect(self.offset_frames)

        # Create text box for offset value
        self.offset_input = QtWidgets.QLineEdit(self)
        self.offset_input.setText("10")  # Default value
        self.offset_input.setStyleSheet(textbox_style)
        self.offset_input.setFixedWidth(50)

        # Create right arrow button
        self.right_button = QtWidgets.QPushButton("→")
        self.right_button.setStyleSheet(button_style)
        self.right_button.setToolTip("Offset frames positively")
        self.right_button.clicked.connect(self.offset_frames)

        self.clip_dropdown = QtWidgets.QComboBox(self)
        self.clip_dropdown.setStyleSheet(textbox_style)
        self.populate_anim_clips()
        self.refresh_button = QtWidgets.QPushButton("Refresh")
        self.refresh_button.setStyleSheet(button_style)
        self.refresh_button.setFixedWidth(50)
        self.refresh_button.setToolTip("Read animclips in the scene")
        self.refresh_button.clicked.connect(self.populate_anim_clips)
        
        animClip_layout = QtWidgets.QHBoxLayout()
        animClip_layout.addWidget(self.clip_dropdown)
        animClip_layout.addWidget(self.refresh_button)

        
        button3_layout = QtWidgets.QHBoxLayout()
        button3_layout.addWidget(self.left_button)
        button3_layout.addWidget(self.offset_input)
        button3_layout.addWidget(self.right_button)
        

        # Add the buttons and dropdown to the main layout
        section4_layout.addLayout(button1_layout)

        section4_layout.addLayout(animClip_layout)
        section4_layout.addLayout(button2_layout)  # Add the button and dropdown in the same row
        section4_layout.addLayout(button3_layout)
        section4_layout.addWidget(template_button2)
        main_layout.addWidget(section4)
        
        
        

        # Section 5: Export Fbx
        section5 = QtWidgets.QGroupBox("Export Fbx")
        section5_layout = QtWidgets.QVBoxLayout(section5)

        export_fbx_button = QtWidgets.QPushButton("Export Fbx", self)
        export_fbx_button.setStyleSheet(button_style)
        export_fbx_button.setToolTip("This button exports an Fbx file, which is not ready for Unreal")
        export_fbx_button.clicked.connect(self.export_fbx)

        prepare_and_export_fbx_button = QtWidgets.QPushButton("Prepare & export Fbx", self)
        prepare_and_export_fbx_button.setStyleSheet(button_style)
        prepare_and_export_fbx_button.setToolTip("Dont not run this on Main scene, only run it on exported Fbx only. This button prepare the scene and exports an Fbx file")
        prepare_and_export_fbx_button.clicked.connect(self.prepare_export_fbx)

        button4_layout = QtWidgets.QHBoxLayout()
        button4_layout.addWidget(export_fbx_button)
        button4_layout.addWidget(prepare_and_export_fbx_button)  
        
        section5_layout.addLayout(button4_layout)
        main_layout.addWidget(section5)

    def browse_folder(self):
        folder_path = QtWidgets.QFileDialog.getExistingDirectory(self, "Select Folder")
        if folder_path:
            self.blendshape_path_box.setText(folder_path)

    def process_obj(self):
        folder_path = self.blendshape_path_box.text()
        if os.path.exists(folder_path):
            print(f"Processing .obj files in folder: {folder_path}")
            processZbrushBlendShapes()
            # Add processing logic here
        else:
            cmds.warning("Folder path is not valid or doesn't exist.")

    def import_update_blendshapes(self):
        print("Import/Update Blendshapes clicked")
        folder_path = self.blendshape_path_box.text()
        ImportUpdateBlendshapesInModelFile(folder_path)
        # Add logic for importing/updating blendshapes here

    def create_rig_file1(self):
        print("Create Rig File 1 clicked")
        # Add logic for creating rig file here

    def create_rig_file2(self):
        print("Create Rig File 2 clicked")
        # Add logic for creating rig file here

    def normalize_selected_joint_rotations(self):
        normalize_to_360 = False
        # if self.sender() == self.normalize_to_360:
        #     normalize_to_360 = True
        normalize_selected_objects_rotation(self.checkbox.isChecked, normalize_to_360)


    def export_fbx(self):
        ExportSelectedAsFbx(self)

    def prepare_export_fbx(self):
        print("Prepare Fbx clicked")
        PrepareFbxForUnreal(self)
    
        
    def offset_frames(self):
        try:
            offset_value = int(self.offset_input.text())
            # Determine the direction based on the button clicked
            if self.sender() == self.left_button:
                offset_value = -offset_value  # Negative for left button
            if ("No Animation Clips" in self.clip_dropdown.currentText()):
                cmds.TimeEditorWindow()
                ShowMessageDialog("Create animation clip in Time editor by selecting complete joint hierachy")
            else:
                OffsetKeyFramesInAnimClip(offset = offset_value,animClipIndex= self.clip_dropdown.currentIndex()+1)
        except ValueError:
            QtWidgets.QMessageBox.warning(self, "Invalid Input", "Please enter a valid integer.")

    def scale_keyframes(self):
        scaleFactor = 1
        if "50%" in self.dropdown.currentText():
            scaleFactor = .5 #half
        elif "200%" in self.dropdown.currentText():
            scaleFactor = 2
        if not scaleFactor == 1:
            if ("No Animation Clips" in self.clip_dropdown.currentText()):
                cmds.TimeEditorWindow()
                ShowMessageDialog("Create animation clip in Time editor by selecting complete joint hierachy")
            else:
                ScaleAnimClip(scaleFactor=scaleFactor ,animClipIndex = self.clip_dropdown.currentIndex()+1)


    def populate_anim_clips(self):
        # Clear the dropdown
        self.clip_dropdown.clear()
        
        # List all animClip nodes in the scene
        anim_clips = listAnimClipoftheScene()
        
        # Add anim clips to the dropdown
        if anim_clips:
            self.clip_dropdown.addItems(anim_clips)
        else:
            self.clip_dropdown.addItem("No Animation Clips Found")

    

# Functions

dirPath = r'D:/Dropbox/Chayan-Only/Rhymes/Characters/meshes/blendshapes/tikkyNikky'
blendshapeNames = ["browDown_L","browDown_R","browInnerUp","browOuterUp_L","browOuterUp_R","cheekPuff","cheekSquint_L","cheekSquint_R","eyeBlinkInter_L","eyeBlinkInter_R","eyeBlink_L","eyeBlink_R","eyeLookDown_L","eyeLookDown_R","eyeLookIn_L","eyeLookIn_R","eyeLookOut_L","eyeLookOut_R","eyeLookUp_L","eyeLookUp_R","eyeSquint_L","eyeSquint_R","eyeWide_L","eyeWide_R","girlHead","jawForward","jawOpen","jaw_L","jaw_R","mouthClose","mouthDimple_L","mouthDimple_R","mouthFrown_L","mouthFrown_R","mouthFunnel","mouthLowerDwn_L","mouthLowerDwn_R","mouthPress_L","mouthPress_R","mouthPucker","mouthRollLower","mouthRollUpper","mouthShrugLower","mouthShrugUpper","mouthSmile_L","mouthSmile_R","mouthStretch_L","mouthStretch_R","mouthUpperUp_L","mouthUpperUp_R","mouth_L","mouth_R","noseSneer_L","noseSneer_R"]

def ShowMessageDialog(message):
    cmds.confirmDialog(message=message, button=["ok","cancel"])

    # if cmds.window("myDialog", exists=True):
    #     cmds.deleteUI("myDialog")
    # window = cmds.window("myDialog", title="Message", widthHeight=(300, 250))
    # cmds.columnLayout(adjustableColumn=True)
    # cmds.textScrollList(append=[message], allowMultiSelection=False, height=100, width=280)
    # cmds.button(label="OK", command="cmds.deleteUI('myDialog')")
    # cmds.showWindow(window)

def softenEdges(meshName,newName):
    cmds.select(meshName,r=True)
    cmds.polySoftEdge(meshName,a=180,ch=1)
    cmds.rename(meshName,newName)
    
def processZbrushBlendShapes():
    for blendshapeName in blendshapeNames:
        filePath = os.path.join(dirPath , blendshapeName +".obj").replace("\\","/")
        if os.path.exists(filePath):
            cmds.file(filePath,o=True, f=True, options="mo=1;lo=0",ignoreVersion=True,typ="OBJ")
            meshName = "ZBrushPolyMesh3D"
            softenEdges(meshName,blendshapeName)
            cmds.file(filePath,es=True,options="mo=1;smoothing=1;normals=1",force=True,typ="OBJexport",pr=True)
        else:
            print(filePath + " = not found")
            
def ImportUpdateBlendshapesInModelFile(dirPath):
    #Import References of blendshapes
    for blendshapeName in blendshapeNames:
        filePath = os.path.join(dirPath , blendshapeName +".obj").replace("\\","/")
        if os.path.exists(filePath):
            cmds.file(filePath, i=True,type="OBJ",ignoreVersion=True,gl=True,mergeNamespacesOnClash=True,namespace=":",options="mo=1;lo=0")
            if not cmds.objExists("|" + blendshapeName):
                meshName = "ZBrushPolyMesh3D"
                softenEdges(meshName,blendshapeName)
            ty = cmds.getAttr("blendshapes|"+blendshapeName + ".translateY")
            tx = cmds.getAttr("blendshapes|"+blendshapeName + ".translateX") 
            cmds.setAttr("|" + blendshapeName  + ".translateY",ty)
            cmds.setAttr("|" +blendshapeName + ".translateX",tx) 
        else:
            print(filePath + " = not found")

    # Parent object name
    parent_name = 'blendshapes'

    # Check if parent exists
    if not cmds.objExists(parent_name):
        cmds.warning(f"Parent object '{parent_name}' does not exist.")
    else:
        orderList = ["browDown_L","browDown_R","browInnerUp","browOuterUp_L","browOuterUp_R","cheekPuff","cheekSquint_L","cheekSquint_R","eyeBlinkInter_L","eyeBlinkInter_R","eyeBlink_L","eyeBlink_R","eyeLookDown_L","eyeLookDown_R","eyeLookIn_L","eyeLookIn_R","eyeLookOut_L","eyeLookOut_R","eyeLookUp_L","eyeLookUp_R","eyeSquint_L","eyeSquint_R","eyeWide_L","eyeWide_R","girlHead","noseSneer_R","noseSneer_L","mouth_R","mouth_L","mouthUpperUp_R","mouthUpperUp_L","mouthStretch_R","mouthStretch_L","mouthSmile_R","mouthSmile_L","mouthShrugUpper","mouthShrugLower","mouthRollUpper","mouthRollLower","mouthPucker","mouthPress_R","mouthPress_L","mouthLowerDwn_R","mouthLowerDwn_L","mouthFunnel","mouthFrown_R","mouthFrown_L","mouthDimple_R","mouthDimple_L","mouthClose","jaw_R","jaw_L","jawOpen","jawForward"]
        for mesh in orderList:
                    # Check if the mesh exists in the scene
                    childMeshName = parent_name + "|" + mesh   
                    if not cmds.objExists("|" + mesh):
                        if cmds.objExists(childMeshName):
                            cmds.parent(childMeshName,world=True)
                    if cmds.objExists("|" + mesh):
                        # Parent the mesh under the specified parent
                                     
                        if (cmds.objExists(childMeshName )):
                            try:
                                cmds.delete(childMeshName)
                            except:
                                print("Couldn't delete - " + childMeshName)
                        cmds.parent("|" + mesh, parent_name)
                        print(f"Successfully parented {mesh} to {parent_name}")
                    else:
                        # Print a warning if the mesh does not exist
                        cmds.warning(f"Mesh '{mesh}' does not exist.")




def normalize_rotation_to_180(rotation,switch):
    """
    Normalizes the rotation to be within the range of -180 to 180 degrees.
    """
    while rotation > 180:
        rotation -= 360
    while rotation <= -180:
        rotation += 360
                  
    # This rokoko mocap usually causes full circle rotation of joint when they start from 180 to -ive value
    # setting any rotation that is 180 to -180 fixes the issue.       
    currRot = -180
    finalRot = 180
    if (switch):
        currRot = 180   
        finalRot = -180
    if rotation == currRot:
        rotation = finalRot  # Set -180 to 180
    return rotation

def normalize_selected_objects_rotation(switch, normalize_between_360):
    """
    Normalizes the rotations of selected objects so that all rotation values
    are within the range of -180 to 180.
    """
    # Get the selected objects
    selected_objects = cmds.ls(selection=True)

    if not selected_objects:
        cmds.warning("No objects selected.")
        return

    for obj in selected_objects:
        # Get current rotation values for X, Y, Z
        rotation_x = cmds.getAttr(f"{obj}.rotateX")
        rotation_y = cmds.getAttr(f"{obj}.rotateY")
        rotation_z = cmds.getAttr(f"{obj}.rotateZ")

        if (normalize_between_360):
            rotation_x = rotation_x % 360
            rotation_y = rotation_y % 360
            rotation_z = rotation_z % 360

        # Normalize the rotations to -180 to 180 range
        normalized_rotation_x = normalize_rotation_to_180(rotation_x, switch)
        normalized_rotation_y = normalize_rotation_to_180(rotation_y, switch)
        normalized_rotation_z = normalize_rotation_to_180(rotation_z, switch)

        # Set the normalized rotations back to the object
        cmds.setAttr(f"{obj}.rotateX", normalized_rotation_x)
        cmds.setAttr(f"{obj}.rotateY", normalized_rotation_y)
        cmds.setAttr(f"{obj}.rotateZ", normalized_rotation_z)
    print("Rotations normalized")

    #cmds.informBox("Rotation Normalized", "All selected objects have been normalized to rotations within -180 to 180 degrees.")

def scale_keyframes(scaleFactor):   
    if scaleFactor == 1:
        return
    
    # Get the selected objects
    selected_objects = cmds.ls(selection=True)

    if not selected_objects:
        cmds.warning("No objects selected.")
        return

    for obj in selected_objects:
        # Get the animation curves of the selected object
        anim_curves = cmds.listConnections(obj, type="animCurve")

        if anim_curves:
            for anim_curve in anim_curves:
                # Scale the keyframes by half
                cmds.scaleKey(anim_curve, timeScale=0.5)
            cmds.warning(f"Scaled keyframes of {obj} to half.")
        else:
            cmds.warning(f"No animation curves found for {obj}.")
    
def scale_keyframe_range(scale_factor=0.5):
    # Get the selected objects
    selected_objects = cmds.ls(selection=True)

    if not selected_objects:
        cmds.warning("No objects selected.")
        return

    for obj in selected_objects:
        # Get all selected keyframes for the object
        selected_keys = cmds.keyframe(obj, query=True, selected=True)

        if not selected_keys:
            cmds.warning(f"No keyframes selected on {obj}.")
            continue

        # Get the minimum and maximum keyframes in the selected range
        start_frame = min(selected_keys)
        end_frame = max(selected_keys)
        mid_point = start_frame

        # Scale down the keyframes by 50% towards the start of the range (mid_point)
        for key in selected_keys:
            # Calculate the new time based on the scale factor
            new_time = mid_point + (key - mid_point) * scale_factor

            # Move the keyframe to the new time
            cmds.keyframe(obj, edit=True, time=(key,), relative=False, timeChange=new_time)

        print(f"Scaled keyframes for {obj} to {scale_factor*100}% between {start_frame} and {end_frame}.")

def createAnimClipFromSelectedHierarchty():
    cmds.select(hierarchy=True)
    # Create a clip in the Time Editor
    #cmds.timeEditorCreateClip()
    mel.eval("TimeEditorCreateClip;")
    
    # Source the teCreateContainer MEL script if it doesn't exist
    if not cmds.objExists('teCreateContainer'):
        cmds.evalDeferred('source teCreateContainer.mel')
    
    # Call the teCreateContainer function
    mel.eval("teCreateContainer(1, 0, \"\");")

def ScaleAnimClip(scaleFactor, animClipIndex):
    startTime = cmds.timeEditorClip(animClipIndex, q=True, startTime=True)
    endTime = cmds.timeEditorClip(animClipIndex, q=True, endTime=True)
    length= endTime - startTime
    newLength = length * scaleFactor
    newEndTime = startTime + newLength;
    print("old end frame: " + str(endTime) + " - new end frame: " + str(newEndTime) )
    cmds.timeEditorClip(clipId= animClipIndex, e=True, scaleEnd= newEndTime)


def OffsetKeyFramesInAnimClip(offset,animClipIndex):
    if animClipIndex >= 1:
        cmds.timeEditorClip(clipId=animClipIndex,e=True,moveClip=offset )
    else:
        print("Select animClip index")


def offset_keyframes(offset):
    # Get the selected objects
    selected_objects = cmds.ls(selection=True)

    if not selected_objects:
        cmds.warning("No objects selected.")
        return
   
    for obj in selected_objects:
        # Get the animation curves of the selected object
        anim_curves = cmds.listConnections(obj, type="animCurve")

        if anim_curves:
            for anim_curve in anim_curves:
                cmds.keyframe(anim_curve, edit=True, timeChange=offset, r=True, iub=True, o="over")
                cmds.warning(f"Moved keyframes of {obj} : {anim_curve} - by {offset} frames.")
        else:
            cmds.warning(f"No animation curves found for {obj}.")

def ExportSelectedAsFbx(self):
    cmds.currentTime(0)
    #Export fbx
    # Open a file save dialog for the user to choose the export file path
    export_file_path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Select Export File Location", "", "FBX Files (*.fbx);;OBJ Files (*.obj);;All Files (*)")
    
    # If the user selected a file path
    if export_file_path:
        print(f"Exporting file to: {export_file_path}")
        # Replace the following with the actual export logic, passing the file path
        Run_fbx_export_command(export_file_path)
    else:
        # If no file was selected (user cancelled), print a message
        print("Export cancelled")

def PrepareFbxForUnreal(self):
    """
    Run this function on exported Fbx to make sure that it is correctly prepared for Unreal import
    Do not run it in the main scene otherwise it will delete some important stuff 
    """

    delete_nodes_by_prefix(["bindPose"])
    delete_nodes_of_types(om.MFn.kFollicle, om.MFn.kIkHandle, om.MFn.kNucleus)
    cmds.currentTime(0)
    transferAnimFromMainCurveToJoint()
    cmds.currentTime(0)
    delete_hidden_meshes()
    # export_file_path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Select Export File Location", "", "FBX Files (*.fbx);;OBJ Files (*.obj);;All Files (*)")
    
    # # If the user selected a file path
    # if export_file_path:
    #     print(f"Exporting file to: {export_file_path}")
    #     # Replace the following with the actual export logic, passing the file path
    #     Run_fbx_export_command(export_file_path)
    # else:
    #     # If no file was selected (user cancelled), print a message
    #     print("Export cancelled")


# Example export logic, replace with actual logic
def Run_fbx_export_command(file_path):

    print(f"Running export command to: {file_path}")
    
    # This is where you would put your actual export command
    # For example, using a Maya command like cmds.file() for exporting:
    cmds.file(file_path, force=True, exportSelected=True, type="FBX export")  # Example for FBX export

def is_shape_node(node):
    # Create an MFnDependencyNode for the given DAG node
    dep_node = om.MFnDependencyNode(node)

    # Get the function set of the node
    node_type = dep_node.type()
    print(dep_node.name() + " : " + str(dep_node.typeName))
    # Check if the node type is kShape using MFn
    if om.MFn.kShape == node_type:
        print(dep_node.name())
        return True
    return False

def transferAnimFromMainCurveToJoint():
    """
    It is important to transfer animation curve from Main_curve of the rig to a joint
    as Unreal only imports joints as a part of Fbx and therefore any animation applied 
    on Main_curve gets lost

    This function add a new joint as a parent of Root_M joint which a child on Main curve
    and then it transfers all animation curves to this newly added joint
    """
    childName = find_with_substring("DeformationSystem")

    targetJointName = "Root"
    
    if not childName is None:
        (newJointName, newJointDag) = add_parent_joint(childName,targetJointName)
        sourceJointName = find_with_substring("rig:Main")
        if sourceJointName == None:
            sourceJointName = find_with_substring("Main")
        if not sourceJointName == None:
            print(newJointDag.fullPathName())
            transfer_animation_curves(sourceJointName, target_dag = newJointDag)
    else:
        print ("Couldn't find rig:Root or rig:Root_M")



def transfer_animation_curves(source_name, target_dag):
    """
    Transfers all animation curves connected to translation, rotation, and scale 
    attributes from a source transform node to a target transform node.
    
    Args:
        source_name (str): The name of the source transform node.
        target_name (str): The name of the target transform node.
    """
    # Set up the selection list and retrieve MObjects for source and target nodes
    print("Start Transfer : " + source_name + " : ")
    print(target_dag.fullPathName())
    selection_list = om.MSelectionList()
    selection_list.add(source_name)
    selection_list.add(target_dag)
    
    source_obj = om.MObject()
    target_obj = om.MObject()
    selection_list.getDependNode(0, source_obj)
    selection_list.getDependNode(1, target_obj)

    source_dag = om.MDagPath()
    selection_list.getDagPath(0, source_dag)
    
    # Set up a dependency node function set for the source
    source_fn = om.MFnDependencyNode(source_obj)
    target_fn = om.MFnDependencyNode(target_obj)
    
    # List of transform attributes we want to transfer
    attributes = ["translateX", "translateY", "translateZ",
                  "rotateX", "rotateY", "rotateZ",
                  "scaleX", "scaleY", "scaleZ"]
    
    # Initialize an MDGModifier to make and undo connections
    dg_modifier = om.MDGModifier()

    for attr in attributes:
        # Get the source attribute plug
        print(attr)
        source_plug = source_fn.findPlug(attr, False)
        
        # Check if there's an animation curve connected to this plug
        connected_plugs = om.MPlugArray()
        if not source_plug == None:
            source_plug.connectedTo(connected_plugs, True, False)  # Get incoming connections only
        
        for i in range(0, connected_plugs.length()):
            plug = connected_plugs[i]
            print("Plug : " + plug.name())
            if plug.node().hasFn(om.MFn.kAnimCurve):
                # Disconnect the animation curve from the source attribute
                dg_modifier.disconnect(plug, source_plug)
                
                # Connect the animation curve to the corresponding target attribute
                target_plug = target_fn.findPlug(attr, False)
                if not target_plug == None:
                    dg_modifier.connect(plug, target_plug)

    # Apply all the disconnections and connections
    dg_modifier.doIt()
    

    transform = om.MFnTransform(source_dag)
    transform.setTranslation(om.MVector(0, 0, 0), om.MSpace.kWorld)
    
    util = om.MScriptUtil()
    util.createFromDouble(0, 0, 0)
    zero = util.asDoublePtr()

    transform.setRotation(zero, om.MSpace.kWorld)

    util.createFromDouble(1.0, 1.0, 1.0)
    one = util.asDoublePtr()
    transform.setScale(one)

    print(f"Animation curves transferred from '{source_name}' to '{target_dag.fullPathName()}'.")


def add_parent_joint(child_joint_name, parent_joint_name=None):
    """
    Adds a new joint as a parent of an existing joint using OpenMaya API.
    Preserves the child joint's world space position.
    
    Args:
        child_joint_name (str): Name of the existing joint that will become the child
        parent_joint_name (str, optional): Name for the new parent joint. If None, 
                                         will use child_joint_name + "_parent"
    
    Returns:
        str: Name of the created parent joint
    """
    # Initialize selection list
    sel = om.MSelectionList()

    # Try to get the child joint
    try:
        sel.add(child_joint_name)
    except:
        raise RuntimeError(f"Could not find joint: {child_joint_name}")

    # Get the child joint's DAG path
    child_dag_path = om.MDagPath()
    sel.getDagPath(0, child_dag_path)
    child_transform = om.MFnTransform(child_dag_path)

    # Store child's original world matrix
    child_world_matrix = child_transform.transformation().asMatrix()

    # Get the child joint's world position for the new parent
    child_pos = child_transform.translation(om.MSpace.kWorld)
    child_rot = om.MQuaternion()
    child_transform.getRotation(child_rot, om.MSpace.kWorld)

    # Create the new parent joint
    dag_mod = om.MDagModifier()
    parent_joint = dag_mod.createNode('joint')
    dag_mod.doIt()

    # Set up the parent joint name
    if parent_joint_name is None:
        parent_joint_name = f"{child_joint_name}_parent"

    parent_joint_fn = om.MFnDependencyNode(parent_joint)
    parent_joint_fn.setName(parent_joint_name)

    # Get the parent joint's transform
    parent_path = om.MDagPath.getAPathTo(parent_joint)
    parent_transform = om.MFnTransform(parent_path)

    # Set the parent joint's position to match the child
    parent_transform.setTranslation(child_pos, om.MSpace.kWorld)
    parent_transform.setRotation(child_rot, om.MSpace.kWorld)

    # Get the child's current parent if any
    if child_transform.parentCount() > 0:
        # Get parent's MObject
        parent_obj = child_transform.parent(0)
        # Convert to DAG path to ensure we have a transform
        parent_dag = om.MDagPath.getAPathTo(parent_obj)
        if parent_dag.hasFn(om.MFn.kTransform):
            # Parent the new joint to the original parent
            dag_mod = om.MDagModifier()
            dag_mod.reparentNode(parent_joint, parent_obj)
            dag_mod.doIt()

    # Parent the child joint under the new parent
    dag_mod = om.MDagModifier()
    dag_mod.reparentNode(child_dag_path.node(), parent_joint)
    dag_mod.doIt()

    # Create MTransformationMatrix from the stored world matrix
    world_tm = om.MTransformationMatrix(child_world_matrix)

    child_transform = om.MFnTransform(child_dag_path)
    child_transform.setTranslation(om.MVector(0, 0, 0), om.MSpace.kObject)
    
    util = om.MScriptUtil()
    util.createFromDouble(0, 0, 0)
    zero = util.asDoublePtr()

    child_transform.setRotation(zero, om.MSpace.kObject)

    util.createFromDouble(1.0, 1.0, 1.0)
    one = util.asDoublePtr()
    child_transform.setScale(one)

    return (parent_joint_fn.name(), om.MDagPath.getAPathTo(parent_joint))


def find_with_substring(name):
    """
    Finds the first node in the scene whose name starts with the specified prefix.
    
    Args:
        prefix (str): The prefix to look for in the NURBS curve names.
    
    Returns:
        str: The name of the NURBS curve if found, otherwise None.
    """

    iter_dag = om.MItDag(om.MItDag.kDepthFirst)
    
    while not iter_dag.isDone():
        # Get the MObject for the current NURBS curve
        curve_obj = iter_dag.currentItem()
        
        # Get the name of the curve
        curve_fn = om.MFnDependencyNode(curve_obj)
        curve_name = curve_fn.name()
        
        # Check if the curve name starts with the specified prefix
        if name in curve_name:
            print(f"Found curve: {curve_name}")
            return curve_name
        
        # Move to the next NURBS curve
        iter_dag.next()
    
    print("No node found with the specified prefix.")
    return None

def find_curve_with_substring(name):
    """
    Finds the first NURBS curve in the scene whose name starts with the specified prefix.
    
    Args:
        prefix (str): The prefix to look for in the NURBS curve names.
    
    Returns:
        str: The name of the NURBS curve if found, otherwise None.
    """
    # Create an iterator for all NURBS curves in the scene
    iter_dag = om.MItDag(om.MItDag.kDepthFirst, om.MFn.kNurbsCurve)
    
    while not iter_dag.isDone():
        # Get the MObject for the current NURBS curve
        curve_obj = iter_dag.currentItem()
        
        # Get the name of the curve
        curve_fn = om.MFnDependencyNode(curve_obj)
        curve_name = curve_fn.name()
        
        # Check if the curve name starts with the specified prefix
        if name in curve_name:
            print(f"Found curve: {curve_name}")
            return curve_name
        
        # Move to the next NURBS curve
        iter_dag.next()
    
    print("No NURBS curve found with the specified prefix.")
    return None


def delete_nodes_by_prefix(prefixes):
    """
    Deletes all dependency nodes whose names start with any of the given prefixes.
    
    Args:
        prefixes (list of str): List of name prefixes to match for deletion.
    """
    # Initialize the DG modifier to handle deletions
    dg_modifier = om.MDGModifier()

    # Create an iterator for all dependency nodes in the scene
    iter = om.MItDependencyNodes(om.MFn.kDependencyNode)

    while not iter.isDone():
        # Get the current object in the iterator
        mObj = iter.thisNode()
        
        # Create a function set for this object
        mFnDependNode = om.MFnDependencyNode(mObj)
        
        # Check if the node name starts with any of the specified prefixes
        node_name = mFnDependNode.name()
        if any(node_name.startswith(prefix) for prefix in prefixes):
            # Queue the node for deletion
            dg_modifier.deleteNode(mObj)
        
        iter.next()

    # Apply all the queued deletions
    dg_modifier.doIt()

def delete_nodes_of_types(*nodeTypes):
    for nodeType in nodeTypes:
        # Create a selection list to store the objects found
        selectionList = om.MSelectionList()
        
        # Add all objects in the scene to the selection list
        #selectionList.add("*", searchChildNamespaces=True)
        
        #Select all objects in the scene
        om.MGlobal.selectByName("*")    
        om.MGlobal.getActiveSelectionList(selectionList)
        
        # Get the iterator for all objects of the specified type
        iter = om.MItSelectionList(selectionList, nodeType)
        
        # Create an empty list to collect all nodes of the specified type to delete
        nodesToDelete = []
        
        # Iterate through all found nodes of the specified type
        while not iter.isDone():
            # Get the dependency node of the current node
            nodeObj = iter.getDependNode()
            
            # Check if the node is a shape node
            if is_shape_node(nodeObj):
                # If it's a shape node, get its parent transform node
                transform_node = om.MFnDagNode(nodeObj.parent(0)).getPath()
                # Append the parent transform node's name to the list of nodes to delete
                nodesToDelete.append(om.MFnDependencyNode(transform_node).name())
            else:
                # If it's not a shape node, append the node's name to the list of nodes to delete
                nodesToDelete.append(om.MFnDependencyNode(nodeObj).name())
            
            # Move to the next item in the iterator
            iter.next()
        
        # Report found nodes
        if nodesToDelete:
            print(f"Found nodes of type {nodeType}: ", nodesToDelete)
            
            # Deleting nodes using maya.cmds
            for node in nodesToDelete:
                # Use maya.cmds to delete the node by its name
                try:
                    cmds.delete(node)
                except:                
                    exc_tuple = sys.exc_info()    
            print(f"All nodes of type {nodeType} have been deleted.")
        else:
            print(f"No nodes of type {nodeType} found in the scene.")


def is_hidden(dagPath):
    """
    Check if a mesh or any of its parents are hidden in the scene.

    Args:
        dagPath (OpenMaya.MDagPath): The DAG path of the mesh node.

    Returns:
        bool: True if the mesh or any of its parents are hidden, False otherwise.
    """
    # Check if the DAG path itself is hidden
    if not cmds.getAttr(f"{dagPath.fullPathName()}.visibility"):
        return True

    # Traverse the hierarchy to check parent visibility
    current_dag = dagPath
    while current_dag.length() > 0:
        if not cmds.getAttr(f"{current_dag.fullPathName()}.visibility"):
            return True
        try:
            current_dag.pop()  # Move to the parent in the hierarchy
        except RuntimeError:
            break

    return False


def delete_object_by_dag_path(dag_path):
    """
    Safely deletes a Maya object based on its MDagPath.

    :param dag_path: An MDagPath object representing the object to delete.
    """
    try:
        # Ensure the input is an MDagPath
        if not isinstance(dag_path, om.MDagPath):
            raise TypeError("Input must be an MDagPath.")

        # Check if the dag_path is still valid in the scene
        if not dag_path.isValid():
            raise RuntimeError("The object no longer exists in the scene.")

        # Get the MObject from the MDagPath
        mobject = dag_path.node()

        # Check if the MObject is valid
        if mobject.isNull():
            raise RuntimeError("Invalid MObject. Cannot delete.")

        # Ensure the object is not referenced (references cannot be deleted directly)
        dep_node = om.MFnDependencyNode(mobject)
        if dep_node.isFromReferencedFile:
            raise RuntimeError("Cannot delete an object from a referenced file.")

        # Use MDGModifier to safely delete the node
        dg_modifier = om.MDGModifier()

        # Disconnect all plugs to ensure no dangling connections
        for i in range(dep_node.attributeCount):
            attr = dep_node.attribute(i)
            plug = om.MPlug(mobject, attr)
            if plug.isConnected:
                connected_plugs = plug.connectedTo(True, True)
                for conn_plug in connected_plugs:
                    dg_modifier.disconnect(plug, conn_plug)

        # Finally, delete the node
        dg_modifier.deleteNode(mobject)
        dg_modifier.doIt()

        print(f"Successfully deleted object: {dag_path.fullPathName()}")

    except Exception as e:
        om.MGlobal.displayError(f"Failed to delete object: {str(e)}")



def delete_hidden_meshes():
    """
    Finds and deletes all hidden meshes in the Maya scene.
    A hidden mesh is defined as a mesh with the visibility attribute set to False
    or marked as an intermediate object.
        """
    selection_list = om.MSelectionList()
    
    # Get the entire scene's dependency graph
    iterator = om.MItDependencyNodes(om.MFn.kMesh)
    
    # List to store deleted mesh names
    delete_meshes = []
    
    while not iterator.isDone():
        try:
            # Get the current mesh node
            mesh_node = iterator.thisNode()
            
            # Create a DAG path for the mesh node
            dag_path = om.MDagPath.getAPathTo(mesh_node)
            
            # Get the transform node (parent)
            transform_node = dag_path.transform()
            
            # Check visibility by getting the visibility attribute
            plug = om.MFnDependencyNode(transform_node).findPlug('visibility', False)
            is_visible = plug.asBool()
            if is_visible:
                is_visible = not is_hidden(dag_path)

            # If not visible, delete the transform
            if not is_visible:
                # Delete the transform (which deletes the mesh)
                #om.MDagModifier().deleteNode(transform_node)

                
                # Store the name of the deleted mesh
                
                transform_dag_path = om.MDagPath.getAPathTo(transform_node)
                delete_meshes.append(transform_dag_path.fullPathName())

        
        except Exception as e:
            print(f"Error processing mesh: {str(e)}")
        
        # Move to the next mesh
        iterator.next()
    
    # Print summary of deletion
    cmds.select(cl=True)
    if delete_meshes:
        print(f"Deleted {len(delete_meshes)} hidden mesh(es):")
        for mesh in delete_meshes:
            cmds.select(mesh,add=True)
    else:
        print("No hidden meshes found in the scene.")

    cmds.delete()
    # Perform the deletion
    #om.MGlobal.executeCommand("delete")
    
    return delete_meshes


def listAnimClipoftheScene(): 
    animClipTypeId = 1094929475
    node_id = om.MTypeId(animClipTypeId).id()
    return findDependNodeWithId(node_id)


def findDependNodeWithId(node_id):
    names = []
    mIt = om.MItDependencyNodes(om.MFn.kDependencyNode)
    while(not mIt.isDone()):
        mObj_current = mIt.thisNode()
        mFnDependNode = om.MFnDependencyNode(mObj_current)
        if mFnDependNode.typeId().id() == node_id:
            print(mFnDependNode.name())
            names.append(mFnDependNode.name())
        mIt.next()
    return names


# Function to run the UI in Maya
def run_blendshape_ui():
    if cmds.window("blendshapeUI", exists=True):
        cmds.deleteUI("blendshapeUI", wnd=True)

    main_window_ptr = omui.MQtUtil.mainWindow()
    maya_main_window = wrapInstance(int(main_window_ptr), QtWidgets.QWidget)

    # Create the UI
    ui = BlendShapeUI(parent=maya_main_window)
    ui.setObjectName("blendshapeUI")
    ui.show()

# Run the UI
run_blendshape_ui()
