from functools import partial

from SyncModulesPython import CameraModule
from .GUITypes import GUITypes
from .TransformGUI import TransformGUI
from .utils import number


class CameraGUI ( TransformGUI ):
	"""
	Transform, plus fov ( vertical, degrees ), aspect, near and far.
	"""

	type = CameraModule.type

	fields = {
		"fov": partial( number, min=1, max=179, soft_min=10, soft_max=170, step=100, precision=1 ),
		"aspect": partial( number, min=0.01, soft_min=0.25, soft_max=4 ),
		"near": partial( number, min=0.001, soft_max=10 ),
		"far": partial( number, min=0.001, soft_min=0.1, soft_max=1000, step=10 )
	}

	@property
	def fov ( self ) -> float:
		return self.module.camera[ "fov" ]

	@fov.setter
	def fov ( self, fov: float ) -> None:
		self.module.updateCamera( { "fov": fov }, True )

	@property
	def aspect ( self ) -> float:
		return self.module.camera[ "aspect" ]

	@aspect.setter
	def aspect ( self, aspect: float ) -> None:
		self.module.updateCamera( { "aspect": aspect }, True )

	@property
	def near ( self ) -> float:
		return self.module.camera[ "near" ]

	@near.setter
	def near ( self, near: float ) -> None:
		self.module.updateCamera( { "near": near }, True )

	@property
	def far ( self ) -> float:
		return self.module.camera[ "far" ]

	@far.setter
	def far ( self, far: float ) -> None:
		self.module.updateCamera( { "far": far }, True )

	def draw ( self, layout ) -> None:
		super( ).draw( layout )

		folder = self.folder( layout, "Camera" )
		if folder is not None:
			for name in ( "fov", "aspect", "near", "far" ):
				folder.prop( self.params, name )


GUITypes.register( CameraGUI )
