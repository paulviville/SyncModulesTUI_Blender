from bpy.props import BoolProperty

from SyncModulesPython import SwitchModule
from .GUICore import GUICore
from .GUITypes import GUITypes


class SwitchGUI ( GUICore ):
	"""
	Checkbox.
	"""

	type = SwitchModule.type

	fields = {
		"value": BoolProperty
	}

	@property
	def value ( self ) -> bool:
		return bool( self.module.value )

	@value.setter
	def value ( self, value: bool ) -> None:
		self.module.toggle( value, True )

	def draw ( self, layout ) -> None:
		super( ).draw( layout )

		layout.prop( self.params, "value" )


GUITypes.register( SwitchGUI )
