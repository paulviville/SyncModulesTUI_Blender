from functools import partial

from SyncModulesPython import AmbientLightModule
from .GUITypes import GUITypes
from .LightGUI import LightGUI
from .utils import number


class AmbientLightGUI ( LightGUI ):
	"""
	Light color and intensity.
	"""

	type = AmbientLightModule.type

	fields = {
		"intensity": partial( number, min=0, soft_max=10 )
	}


GUITypes.register( AmbientLightGUI )
