"""
SyncModules, Blender GUIs: controls of the modules of a registry, in the sidebar of the 3D view.

Importing the package registers every GUI in GUITypes. A module type without a GUI uses the GUI of its
closest parent type ( GUICore at least ).
"""

from .GUICore import GUICore
from .GUITypes import GUITypes
from .GUIRegistry import GUIRegistry

from .AmbientLightGUI import AmbientLightGUI
from .CameraGUI import CameraGUI
from .DirectionalLightGUI import DirectionalLightGUI
from .LightGUI import LightGUI
from .LineGUI import LineGUI
from .ObjectGUI import ObjectGUI
from .OPrimitiveGUI import OPrimitiveGUI
from .PointLightGUI import PointLightGUI
from .ScalarGUI import ScalarGUI
from .SpotLightGUI import SpotLightGUI
from .SwitchGUI import SwitchGUI
from .TextGUI import TextGUI
from .TransformGUI import TransformGUI
from .TriggerGUI import TriggerGUI
from .Vector3GUI import Vector3GUI
