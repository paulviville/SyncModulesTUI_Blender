import math
from functools import partial

from SyncModulesPython import SpotLightModule
from .GUITypes import GUITypes
from .PointLightGUI import PointLightGUI
from .utils import number


class SpotLightGUI ( PointLightGUI ):
	"""
	Point light, plus penumbra and angle ( shown in degrees, radians in the module ).
	"""

	type = SpotLightModule.type

	fields = {
		"penumbra": partial( number, min=0, max=1 ),
		"angle": partial( number, subtype="ANGLE", min=0, max=math.pi / 2, step=100, description="Between the axis and the side of the cone" )
	}

	@property
	def penumbra ( self ) -> float:
		return self.module.penumbra

	@penumbra.setter
	def penumbra ( self, penumbra: float ) -> None:
		self.module.setPenumbra( penumbra, True )

	@property
	def angle ( self ) -> float:
		return self.module.angle

	@angle.setter
	def angle ( self, angle: float ) -> None:
		self.module.setAngle( angle, True )

	def drawLight ( self, layout ) -> None:
		super( ).drawLight( layout )

		layout.prop( self.params, "penumbra", slider=True )
		layout.prop( self.params, "angle", slider=True )


GUITypes.register( SpotLightGUI )
