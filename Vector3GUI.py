from SyncModulesPython import Vector3Module
from .GUICore import GUICore
from .GUITypes import GUITypes
from .utils import vector3


class Vector3GUI ( GUICore ):
	"""
	x, y, z.
	"""

	type = Vector3Module.type

	fields = {
		"vector": vector3
	}

	@property
	def vector ( self ) -> list:
		return self.module.vector

	@vector.setter
	def vector ( self, vector: list ) -> None:
		self.module.updateVector( vector, True )

	def draw ( self, layout ) -> None:
		super( ).draw( layout )

		layout.prop( self.params, "vector" )


GUITypes.register( Vector3GUI )
