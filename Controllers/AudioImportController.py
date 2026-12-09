from pathlib import Path

from .utils import readFile, toDataURL

### Largest audio file accepted, in bytes. The file travels in one payload, as a base64 data URL
### ( 4 / 3 of the file size ), to every peer and in the server state: raise with care.
MAX_AUDIO_FILE_SIZE = 10 * 1024 * 1024

### extension -> mime type
MIME_TYPES = {
	".mp3": "audio/mpeg",
	".ogg": "audio/ogg",
	".oga": "audio/ogg",
	".wav": "audio/wav",
	".m4a": "audio/mp4",
	".aac": "audio/aac",
	".flac": "audio/flac",
	".webm": "audio/webm"
}


class AudioImportController:
	"""
	Imports audio files into AudioModules or PositionalAudioModules ( synced ): the whole file in the
	module data ( `{ name, type, data: data URL, duration }` ). Files over MAX_AUDIO_FILE_SIZE and files
	that cannot be decoded are refused.

	The duration is read by the audio library of Blender ( aud ): files are refused outside Blender.
	"""

	extensions = tuple( MIME_TYPES )

	def __init__ ( self, registry ):
		"""
		:param registry: ModulesRegistry, for created modules
		"""
		self._registry = registry

	def importAudio ( self, path: str, module=None, parent=None, label: str=None, type: str="AudioModule" ):
		"""
		Checks and decodes the file before creating anything.

		:param path: audio file
		:param module: AudioModule, created if omitted
		:param parent: ObjectModule, for a created module
		:param label: for a created module, file name if omitted
		:param type: of a created module
		:return: module
		:raises ValueError: if the file is too large or cannot be decoded
		"""
		name = Path( path ).name
		content = readFile( path, MAX_AUDIO_FILE_SIZE )
		duration = self._duration( path, name )
		mimeType = MIME_TYPES.get( Path( path ).suffix.lower( ), "application/octet-stream" )

		if module is None:
			module = self._registry.addModule( type, sync=True, label=label or name )
			if parent is not None:
				parent.addChildren( [ module.UUID ], True )

		module.setData( { "name": name, "type": mimeType, "data": toDataURL( content, mimeType ), "duration": duration }, True )
		return module

	@staticmethod
	def _duration ( path: str, name: str ) -> float:
		"""
		:param path: audio file
		:param name: file name, for errors
		:return: seconds
		:raises ValueError: if the file cannot be decoded
		"""
		try:
			import aud
			sound = aud.Sound( path )
			return sound.length / sound.specs[ 0 ]
		except Exception as error:
			raise ValueError( f"{ name }: cannot decode the audio ( { error } )" ) from error
