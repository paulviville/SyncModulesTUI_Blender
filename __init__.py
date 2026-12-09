"""
SyncModules, Blender GUIs: controls of the modules of a registry, in the sidebar of the 3D view.

Importing the package registers every GUI in GUITypes. A module type without a GUI uses the GUI of its
closest parent type ( GUICore at least ).
"""

from .GUICore import GUICore
from .GUITypes import GUITypes
from .GUIRegistry import GUIRegistry

from .AmbientLightGUI import AmbientLightGUI
from .AudioGUI import AudioGUI
from .AvatarGUI import AvatarGUI
from .CameraGUI import CameraGUI
from .DirectionalLightGUI import DirectionalLightGUI
from .Image360GUI import Image360GUI
from .ImageGUI import ImageGUI
from .LightGUI import LightGUI
from .LineGUI import LineGUI
from .MeshGUI import MeshGUI
from .NoteGUI import NoteGUI
from .ObjectGUI import ObjectGUI
from .OPrimitiveGUI import OPrimitiveGUI
from .PingGUI import PingGUI
from .PointLightGUI import PointLightGUI
from .PositionalAudioGUI import PositionalAudioGUI
from .ScalarGUI import ScalarGUI
from .SpotLightGUI import SpotLightGUI
from .SwitchGUI import SwitchGUI
from .TextGUI import TextGUI
from .TextLogGUI import TextLogGUI
from .TransformGUI import TransformGUI
from .TriggerGUI import TriggerGUI
from .Vector3GUI import Vector3GUI
