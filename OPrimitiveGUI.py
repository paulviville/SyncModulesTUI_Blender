from functools import partial

from bpy.props import EnumProperty

from SyncModulesPython import OPrimitiveModule
from SyncModulesPython.Core.utils import constantsValues
from .GUITypes import GUITypes
from .ObjectGUI import ObjectGUI
from .utils import color


class OPrimitiveGUI ( ObjectGUI ):
	"""
	Object, plus primitive type and color, alpha included.
	"""

	type = OPrimitiveModule.type

	fields = {
		"primitive": partial( EnumProperty, items=[ ( name, name, "" ) for name in constantsValues( OPrimitiveModule.primitiveTypes ) ] ),
		"color": partial( color, size=4 )
	}

	@property
	def primitive ( self ) -> str:
		return self.module.primitive

	@primitive.setter
	def primitive ( self, primitive: str ) -> None:
		self.module.setPrimitive( primitive, True )

	@property
	def color ( self ) -> list:
		return self.module.color

	@color.setter
	def color ( self, color: list ) -> None:
		self.module.setColor( color, True )

	def draw ( self, layout ) -> None:
		super( ).draw( layout )

		folder = self.folder( layout, "Primitive" )
		if folder is not None:
			folder.prop( self.params, "primitive" )
			folder.prop( self.params, "color" )


GUITypes.register( OPrimitiveGUI )
