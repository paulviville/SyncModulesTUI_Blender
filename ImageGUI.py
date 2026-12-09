from SyncModulesPython import ImageModule
from .GUITypes import GUITypes
from .ObjectGUI import ObjectGUI
from .Controllers.ImageImportController import ImageImportController


class ImageGUI ( ObjectGUI ):
	"""
	Object, plus the "Image" folder: import ( png, jpg, jpeg, webp ), thumbnail and size. The thumbnail
	and the size come from the view of the module.
	"""

	type = ImageModule.type

	def setCallbacks ( self ) -> None:
		super( ).setCallbacks( )

		### the view listens first: its image is already set
		self.listen( self.module.commands.setImage, lambda data, change: self._makeThumbnail( ) )

	def importImage ( self, path: str ) -> None:
		"""
		:param path: image file, sent in this module ( synced )
		"""
		ImageImportController( self.module.registry ).importImage( path, module=self.module )

	def draw ( self, layout ) -> None:
		super( ).draw( layout )

		folder = self.folder( layout, "Image" )
		if folder is None:
			return

		image = self._image( )
		if self.module.image is None:
			folder.label( text="none" )
		elif image is None or image.size[ 0 ] == 0:
			folder.label( text="unreadable image", icon="ERROR" )
		else:
			folder.label( text=f"{ image.size[ 0 ] } x { image.size[ 1 ] }" )
			if image.preview is not None:
				folder.template_icon( icon_value=image.preview.icon_id, scale=6 )
		self.fileButton( folder, "importImage", "import image", ImageImportController.extensions, tooltip="Import an image in this module" )

	def _image ( self ):
		"""
		:return: bpy.types.Image of the view, None if none
		"""
		view = self.registry.getView( self.module.UUID ) if self.registry is not None else None
		return getattr( view, "image", None )

	def _makeThumbnail ( self ) -> None:
		"""
		Asks Blender for the preview of the image: drawing must not change Blender data.
		"""
		image = self._image( )
		if image is not None:
			image.preview_ensure( )


GUITypes.register( ImageGUI )
