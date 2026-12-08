from functools import partial

from SyncModulesPython import ScalarModule
from .GUICore import GUICore
from .GUITypes import GUITypes
from .utils import number


class ScalarGUI ( GUICore ):
	"""
	Slider from 0 to 1, other values can be typed.
	"""

	type = ScalarModule.type

	fields = {
		"value": partial( number, soft_min=0, soft_max=1 )
	}

	@property
	def value ( self ) -> float:
		return self.module.value

	@value.setter
	def value ( self, value: float ) -> None:
		self.module.updateValue( value, True )

	def draw ( self, layout ) -> None:
		super( ).draw( layout )

		layout.prop( self.params, "value", slider=True )


GUITypes.register( ScalarGUI )
