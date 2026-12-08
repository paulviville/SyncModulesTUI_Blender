import math
from functools import partial

from bpy.props import FloatVectorProperty

from SyncModulesPython import TransformModule
from .GUICore import GUICore
from .GUITypes import GUITypes
from .utils import vector3


def quaternionToEuler ( quaternion: list ) -> list:
	"""
	Same angles as the JS GUI. Not mathutils: it can choose other angles for the same rotation.

	:param quaternion: [ x, y, z, w ]
	:return: [ x, y, z ] in radians, XYZ order of three.js
	"""
	x, y, z, w = quaternion
	m11 = 1 - 2 * ( y * y + z * z )
	m12 = 2 * ( x * y - w * z )
	m13 = 2 * ( x * z + w * y )
	m22 = 1 - 2 * ( x * x + z * z )
	m23 = 2 * ( y * z - w * x )
	m32 = 2 * ( y * z + w * x )
	m33 = 1 - 2 * ( x * x + y * y )

	ey = math.asin( min( 1, max( -1, m13 ) ) )
	if abs( m13 ) < 0.9999999:
		return [ math.atan2( -m23, m33 ), ey, math.atan2( -m12, m11 ) ]
	return [ math.atan2( m32, m22 ), ey, 0 ]


def eulerToQuaternion ( euler: list ) -> list:
	"""
	:param euler: [ x, y, z ] in radians, XYZ order of three.js
	:return: [ x, y, z, w ]
	"""
	c1, c2, c3 = [ math.cos( angle / 2 ) for angle in euler ]
	s1, s2, s3 = [ math.sin( angle / 2 ) for angle in euler ]

	return [
		s1 * c2 * c3 + c1 * s2 * s3,
		c1 * s2 * c3 - s1 * c2 * s3,
		c1 * c2 * s3 + s1 * s2 * c3,
		c1 * c2 * c3 - s1 * s2 * s3
	]


class TransformGUI ( GUICore ):
	"""
	Translation, rotation ( Euler angles, same as the JS GUI ) and scale, as in the module: relative to
	its parent, Y up.
	"""

	type = TransformModule.type

	fields = {
		"translation": vector3,
		"rotation": partial( FloatVectorProperty, size=3, subtype="EULER", step=100, precision=3 ),
		"scale": partial( vector3, soft_min=0.01 )
	}

	def __init__ ( self, module: TransformModule, registry=None ):
		"""
		:param module: module to edit
		:param registry: GUIRegistry holding the GUI
		"""
		self._euler = ( None, None ) ### last quaternion of the module, and its angles

		super( ).__init__( module, registry )

	@property
	def translation ( self ) -> list:
		return self.module.transform[ "translation" ]

	@translation.setter
	def translation ( self, translation: list ) -> None:
		self.module.updateTransform( { "translation": translation }, True )

	@property
	def rotation ( self ) -> list:
		"""
		:return: [ x, y, z ] in radians. The angles being edited stay as typed: other angles can give
			the same quaternion
		"""
		quaternion = self.module.transform[ "rotation" ]
		if quaternion != self._euler[ 0 ]:
			self._euler = ( quaternion, quaternionToEuler( quaternion ) )
		return self._euler[ 1 ][ : ]

	@rotation.setter
	def rotation ( self, rotation: list ) -> None:
		quaternion = eulerToQuaternion( rotation )
		self._euler = ( quaternion, rotation )
		self.module.updateTransform( { "rotation": quaternion }, True )

	@property
	def scale ( self ) -> list:
		return self.module.transform[ "scale" ]

	@scale.setter
	def scale ( self, scale: list ) -> None:
		self.module.updateTransform( { "scale": scale }, True )

	def draw ( self, layout ) -> None:
		super( ).draw( layout )

		folder = self.folder( layout, "Transform" )
		if folder is not None:
			folder.prop( self.params, "translation" )
			folder.prop( self.params, "rotation" )
			folder.prop( self.params, "scale" )


GUITypes.register( TransformGUI )
