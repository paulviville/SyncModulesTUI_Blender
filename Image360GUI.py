from SyncModulesPython import Image360Module
from .GUITypes import GUITypes
from .ImageGUI import ImageGUI


class Image360GUI ( ImageGUI ):
	"""
	Same as ImageGUI ( equirectangular image ).
	"""

	type = Image360Module.type


GUITypes.register( Image360GUI )
