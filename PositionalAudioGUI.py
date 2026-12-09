from functools import partial

from bpy.props import EnumProperty

from SyncModulesPython import PositionalAudioModule
from .AudioGUI import AudioGUI
from .GUITypes import GUITypes
from .utils import number

angle = partial( number, min=0, max=360, step=100, precision=0 ) ### degrees in the module


class PositionalAudioGUI ( AudioGUI ):
	"""
	Audio, plus distance attenuation and directional cone ( synced ). The cone helper of the JS views has no
	Blender view: not shown.
	"""

	type = PositionalAudioModule.type

	fields = {
		"refDistance": partial( number, min=0, soft_max=100 ),
		"maxDistance": partial( number, min=0, soft_max=10000, step=100 ),
		"rolloffFactor": partial( number, min=0, soft_max=10 ),
		"distanceModel": partial( EnumProperty, items=[ ( model, model, "" ) for model in PositionalAudioModule.distanceModels ] ),
		"innerAngle": angle,
		"outerAngle": angle,
		"outerGain": partial( number, min=0, max=1 )
	}

	@property
	def refDistance ( self ) -> float:
		return self.module.refDistance

	@refDistance.setter
	def refDistance ( self, refDistance: float ) -> None:
		self.module.setRefDistance( refDistance, True )

	@property
	def maxDistance ( self ) -> float:
		return self.module.maxDistance

	@maxDistance.setter
	def maxDistance ( self, maxDistance: float ) -> None:
		self.module.setMaxDistance( maxDistance, True )

	@property
	def rolloffFactor ( self ) -> float:
		return self.module.rolloffFactor

	@rolloffFactor.setter
	def rolloffFactor ( self, rolloffFactor: float ) -> None:
		self.module.setRolloffFactor( rolloffFactor, True )

	@property
	def distanceModel ( self ) -> str:
		return self.module.distanceModel

	@distanceModel.setter
	def distanceModel ( self, distanceModel: str ) -> None:
		self.module.setDistanceModel( distanceModel, True )

	def drawAudio ( self, layout ) -> None:
		super( ).drawAudio( layout )

		for name in ( "refDistance", "maxDistance", "rolloffFactor", "distanceModel" ):
			layout.prop( self.params, name )
		layout.label( text="Cone" )
		for name in ( "innerAngle", "outerAngle", "outerGain" ):
			layout.prop( self.params, name, slider=name == "outerGain" )

	@staticmethod
	def _coneProperty ( name: str ) -> property:
		"""
		:param name: field of the directional cone
		:return: property of the field, the other fields are kept
		"""
		def get ( self ) -> float:
			return self.module.cone[ name ]

		def set ( self, value: float ) -> None:
			self.module.setDirectionalCone( { name: value }, True )

		return property( get, set )


for name in ( "innerAngle", "outerAngle", "outerGain" ):
	setattr( PositionalAudioGUI, name, PositionalAudioGUI._coneProperty( name ) )

GUITypes.register( PositionalAudioGUI )
