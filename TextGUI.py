from bpy.props import StringProperty

from SyncModulesPython import TextModule
from .GUICore import GUICore
from .GUITypes import GUITypes


class TextGUI ( GUICore ):
	"""
	Text field, sent when validated ( the JS one sends each keystroke ).
	"""

	type = TextModule.type

	fields = {
		"text": StringProperty
	}

	@property
	def text ( self ) -> str:
		return self.module.text

	@text.setter
	def text ( self, text: str ) -> None:
		self.module.updateText( text, True )

	def draw ( self, layout ) -> None:
		super( ).draw( layout )

		layout.prop( self.params, "text" )


GUITypes.register( TextGUI )
