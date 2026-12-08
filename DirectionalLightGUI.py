from functools import partial

from SyncModulesPython import DirectionalLightModule
from .GUITypes import GUITypes
from .LightGUI import LightGUI
from .utils import number, vector3


class DirectionalLightGUI ( LightGUI ):
	"""
	Light, plus the target.
	"""

	type = DirectionalLightModule.type

	fields = {
		"intensity": partial( number, min=0, soft_max=10 ),
		"target": vector3
	}

	@property
	def target ( self ) -> list:
		return self.module.target

	@target.setter
	def target ( self, target: list ) -> None:
		self.module.setTarget( target, True )

	def drawLight ( self, layout ) -> None:
		super( ).drawLight( layout )

		layout.prop( self.params, "target" )


GUITypes.register( DirectionalLightGUI )
