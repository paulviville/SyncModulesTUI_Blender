from pathlib import Path

from .utils import readFile, toDataURL

### extension -> mime type
MIME_TYPES = {
	".png": "image/png",
	".jpg": "image/jpeg",
	".jpeg": "image/jpeg",
	".webp": "image/webp"
}


class ImageImportController:
	"""
	Imports image files into ImageModules and Image360Modules ( synced ), as data URLs.
	"""

	extensions = tuple( MIME_TYPES )

	def __init__ ( self, registry ):
		"""
		:param registry: ModulesRegistry, for created modules
		"""
		self._registry = registry

	def importImage ( self, path: str, module=None, parent=None, label: str=None, type: str="ImageModule" ):
		"""
		:param path: png, jpg, jpeg or webp file
		:param module: ImageModule, created if omitted
		:param parent: ObjectModule, for a created module
		:param label: for a created module, file name if omitted
		:param type: of a created module
		:return: module
		:raises ValueError: if the extension is not accepted
		"""
		mimeType = MIME_TYPES.get( Path( path ).suffix.lower( ) )
		if mimeType is None:
			raise ValueError( f"{ Path( path ).name }: not one of { ', '.join( self.extensions ) }" )

		image = toDataURL( readFile( path ), mimeType )

		if module is None:
			module = self._registry.addModule( type, sync=True, label=label or Path( path ).name )
			if parent is not None:
				parent.addChildren( [ module.UUID ], True )

		module.setImage( image, True )
		return module
