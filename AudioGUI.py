from functools import partial

from bpy.props import BoolProperty

from SyncModulesPython import AudioModule
from .GUITypes import GUITypes
from .ObjectGUI import ObjectGUI
from .Controllers.AudioImportController import AudioImportController
from .utils import number


class AudioGUI ( ObjectGUI ):
	"""
	Object, plus the "Audio" folder: import, file name, playback state, play / pause / stop, loop and
	volume. Every change is synced. Children add their fields with drawAudio.
	Blender does not play the audio: the controls are for the other peers.
	"""

	type = AudioModule.type

	fields = {
		"loop": BoolProperty,
		"volume": partial( number, min=0, soft_max=1 )
	}

	@property
	def loop ( self ) -> bool:
		return bool( self.module.loop )

	@loop.setter
	def loop ( self, loop: bool ) -> None:
		self.module.setLoop( loop, True )

	@property
	def volume ( self ) -> float:
		return self.module.volume

	@volume.setter
	def volume ( self, volume: float ) -> None:
		self.module.setVolume( volume, True )

	def importAudio ( self, path: str ) -> None:
		"""
		:param path: audio file, sent in this module ( synced )
		"""
		AudioImportController( self.module.registry ).importAudio( path, module=self.module )

	def play ( self ) -> None:
		self.module.play( True, True )

	def pause ( self ) -> None:
		self.module.play( False, True )

	def stop ( self ) -> None:
		self.module.stop( True )

	def draw ( self, layout ) -> None:
		super( ).draw( layout )

		folder = self.folder( layout, "Audio" )
		if folder is not None:
			self.drawAudio( folder )

	def drawAudio ( self, layout ) -> None:
		"""
		Extend in children, calling `super( ).drawAudio( layout )` first.

		:param layout: bpy.types.UILayout of the folder
		"""
		data = self.module.data
		playback = self.module.playback
		state = "playing" if playback[ "playing" ] else f"paused ( { playback[ 'offset' ]:.1f} s )" if playback[ "offset" ] > 0 else "stopped"

		layout.label( text="none" if data is None else data.get( "name" ) or "unnamed", icon="SOUND", translate=False )
		self.fileButton( layout, "importAudio", "import audio", AudioImportController.extensions, tooltip="Import an audio file in this module" )

		row = layout.row( align=True )
		self.button( row, "play", icon="PLAY", tooltip="Play, for every peer" )
		self.button( row, "pause", icon="PAUSE", tooltip="Pause, for every peer" )
		self.button( row, "stop", icon="REW", tooltip="Stop, for every peer" )
		row.label( text=state )

		layout.prop( self.params, "loop" )
		layout.prop( self.params, "volume", slider=True )


GUITypes.register( AudioGUI )
