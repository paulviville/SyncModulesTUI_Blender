from SyncModulesPython import LineModule
from .GUICore import GUICore
from .GUITypes import GUITypes
from .utils import vector3


class LineGUI ( GUICore ):
	"""
	origin and end.
	"""

	type = LineModule.type

	fields = {
		"origin": vector3,
		"end": vector3
	}

	@property
	def origin ( self ) -> list:
		return self.module.line[ "origin" ]

	@origin.setter
	def origin ( self, origin: list ) -> None:
		self.module.updateLine( { "origin": origin }, True )

	@property
	def end ( self ) -> list:
		return self.module.line[ "end" ]

	@end.setter
	def end ( self, end: list ) -> None:
		self.module.updateLine( { "end": end }, True )

	def draw ( self, layout ) -> None:
		super( ).draw( layout )

		layout.prop( self.params, "origin" )
		layout.prop( self.params, "end" )


GUITypes.register( LineGUI )
