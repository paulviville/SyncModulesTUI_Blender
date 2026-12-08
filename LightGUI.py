from functools import partial

from SyncModulesPython import LightModule
from .GUITypes import GUITypes
from .ObjectGUI import ObjectGUI
from .utils import color, number


class LightGUI ( ObjectGUI ):
	"""
	Object, plus the "Light" folder: color and intensity. Children add their fields with drawLight.
	"""

	type = LightModule.type

	fields = {
		"color": partial( color, size=3 ),
		"intensity": partial( number, min=0, soft_max=100 )
	}

	@property
	def color ( self ) -> list:
		return self.module.color

	@color.setter
	def color ( self, color: list ) -> None:
		self.module.setColor( color, True )

	@property
	def intensity ( self ) -> float:
		return self.module.intensity

	@intensity.setter
	def intensity ( self, intensity: float ) -> None:
		self.module.setIntensity( intensity, True )

	def draw ( self, layout ) -> None:
		super( ).draw( layout )

		folder = self.folder( layout, "Light" )
		if folder is not None:
			self.drawLight( folder )

	def drawLight ( self, layout ) -> None:
		"""
		Extend in children, calling `super( ).drawLight( layout )` first.

		:param layout: bpy.types.UILayout of the folder
		"""
		layout.prop( self.params, "color" )
		layout.prop( self.params, "intensity" )


GUITypes.register( LightGUI )
