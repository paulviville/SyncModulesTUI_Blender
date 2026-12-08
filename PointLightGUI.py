from functools import partial

from SyncModulesPython import PointLightModule
from .GUITypes import GUITypes
from .LightGUI import LightGUI
from .utils import number


class PointLightGUI ( LightGUI ):
	"""
	Light, plus decay and distance.
	"""

	type = PointLightModule.type

	fields = {
		"decay": partial( number, min=0, soft_max=100, description="Not shown in Blender, where it is always 2" ),
		"distance": partial( number, min=0, soft_max=100, description="0: no limit. Only shown by EEVEE in Blender" )
	}

	@property
	def decay ( self ) -> float:
		return self.module.decay

	@decay.setter
	def decay ( self, decay: float ) -> None:
		self.module.setDecay( decay, True )

	@property
	def distance ( self ) -> float:
		return self.module.distance

	@distance.setter
	def distance ( self, distance: float ) -> None:
		self.module.setDistance( distance, True )

	def drawLight ( self, layout ) -> None:
		super( ).drawLight( layout )

		layout.prop( self.params, "decay" )
		layout.prop( self.params, "distance" )


GUITypes.register( PointLightGUI )
