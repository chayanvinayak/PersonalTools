from PySide2 import QtWidgets, QtCore
import maya.cmds as cmds
import maya.mel as mel
import shiboken2
import maya.OpenMayaUI as omui

uiTitle = "Prepare Rokoko MoCap"

def get_maya_main_window():
    """
    Get the main Maya window as a QWidget instance.
    """
    maya_main_window_ptr = omui.MQtUtil.mainWindow()
    return shiboken2.wrapInstance(int(maya_main_window_ptr), QtWidgets.QWidget)

class SimpleUI(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super(SimpleUI, self).__init__(parent)

        self.setWindowTitle(uiTitle)
        self.setFixedSize(350, 150)

        # Create buttons
        self.button1 = QtWidgets.QPushButton("Normalize rotation between 180 to -180", self)
        self.button1.setToolTip("This normalizes rotation to fix joint flipping issue")
        
        
        self.button2 = QtWidgets.QPushButton("Scale keyframes/animation", self)
        self.button2.setToolTip("This scales keyframe range to half or double if mocap is recorded with scaled/slowed down audio")
        #self.button3 = QtWidgets.QPushButton("Run Function 3", self)

        # Create a dropdown (ComboBox) next to the second button
        self.dropdown = QtWidgets.QComboBox(self)
        self.dropdown.addItems(["Double length (200%)", "Half length (50%)"])

        # Create layout and add widgets
        layout = QtWidgets.QVBoxLayout(self)

        # Layout for the second button and dropdown
        button2_layout = QtWidgets.QHBoxLayout()
        button2_layout.addWidget(self.button2)
        button2_layout.addWidget(self.dropdown)
        
        # Frame offset buttons
        # Create left arrow button
        self.left_button = QtWidgets.QPushButton("←")
        self.left_button.setToolTip("Offset frames negatively")
        self.left_button.clicked.connect(self.offset_frames)

        # Create text box for offset value
        self.offset_input = QtWidgets.QLineEdit(self)
        self.offset_input.setText("10")  # Default value
        self.offset_input.setFixedWidth(50)

        # Create right arrow button
        self.right_button = QtWidgets.QPushButton("→")
        self.right_button.setToolTip("Offset frames positively")
        self.right_button.clicked.connect(self.offset_frames)
        
        button3_layout = QtWidgets.QHBoxLayout()
        button3_layout.addWidget(self.left_button)
        button3_layout.addWidget(self.offset_input)
        button3_layout.addWidget(self.right_button)

        # Add the buttons and dropdown to the main layout
        layout.addWidget(self.button1)
        layout.addLayout(button2_layout)  # Add the button and dropdown in the same row
        layout.addLayout(button3_layout)
        

        #layout.addWidget(self.button3)

        # Connect buttons to functions
        self.button1.clicked.connect(normalize_selected_objects_rotation_to_180)
        self.button2.clicked.connect(scale_keyframes)
        #self.button3.clicked.connect(self.run_function_3)
        
        
    def offset_frames(self):
        try:
            offset_value = int(self.offset_input.text())
            # Determine the direction based on the button clicked
            if self.sender() == self.left_button:
                offset_value = -offset_value  # Negative for left button
            offset_keyframes(offset_value)
        except ValueError:
            QtWidgets.QMessageBox.warning(self, "Invalid Input", "Please enter a valid integer.")



def normalize_rotation_to_180(rotation):
    """
    Normalizes the rotation to be within the range of -180 to 180 degrees.
    """
    while rotation > 180:
        rotation -= 360
    while rotation <= -180:
        rotation += 360
                  
    # This rokoko mocap usually causes full circle rotation of joint when they start from 180 to -ive value
    # setting any rotation that is 180 to -180 fixes the issue.                
    if rotation == 180:
        rotation = -180  # Set -180 to 180
    return rotation
    

def normalize_selected_objects_rotation_to_180():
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

        # Normalize the rotations to -180 to 180 range
        normalized_rotation_x = normalize_rotation_to_180(rotation_x)
        normalized_rotation_y = normalize_rotation_to_180(rotation_y)
        normalized_rotation_z = normalize_rotation_to_180(rotation_z)

        # Set the normalized rotations back to the object
        cmds.setAttr(f"{obj}.rotateX", normalized_rotation_x)
        cmds.setAttr(f"{obj}.rotateY", normalized_rotation_y)
        cmds.setAttr(f"{obj}.rotateZ", normalized_rotation_z)

    #cmds.informBox("Rotation Normalized", "All selected objects have been normalized to rotations within -180 to 180 degrees.")


def scale_keyframes(percentageText):
    scaleFactor = 1
    if "200%" in percentageText:
        scaleFactor = 2
    elif "50%" in percentageText:
        scaleFactor = 0.5
    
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



def show_ui():
    maya_main_window = get_maya_main_window()

    # Check if the UI already exists, if so, close it
    try:
        for widget in maya_main_window.findChildren(QtWidgets.QDialog, uiTitle):
            widget.close()
    except:
        pass

    # Create and show the UI
    ui = SimpleUI(parent=maya_main_window)
    ui.show()

# Run the UI in Maya
show_ui()
