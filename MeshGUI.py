from SyncModulesPython import MeshModule
from .GUITypes import GUITypes
from .ObjectGUI import ObjectGUI
from .Controllers.GLBImportController import GLBImportController


class MeshGUI ( ObjectGUI ):
	"""
	Object, plus the "Mesh" folder: glb import ( whole file in this module ) and mesh name.
	"""

	type = MeshModule.type

	def importMesh ( self, path: str ) -> None:
		"""
		:param path: glb file, sent in this module ( synced )
		"""
		GLBImportController( self.module.registry ).importAsMesh( path, module=self.module )

	def draw ( self, layout ) -> None:
		super( ).draw( layout )

		folder = self.folder( layout, "Mesh" )
		if folder is not None:
			data = self.module.data
			folder.label( text="none" if data is None else data.get( "name" ) or "unnamed", icon="MESH_DATA", translate=False )
			self.fileButton( folder, "importMesh", "import glb", GLBImportController.extensions, tooltip="Import a glb file in this module" )


GUITypes.register( MeshGUI )
