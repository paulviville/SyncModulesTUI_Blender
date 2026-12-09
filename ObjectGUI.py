from SyncModulesPython import ObjectModule
from .GUITypes import GUITypes
from .TransformGUI import TransformGUI
from .Controllers.GLBImportController import GLBImportController
from .utils import moduleName


class ObjectGUI ( TransformGUI ):
	"""
	Transform, plus the "Scene graph" folder: parent choice ( root or another ObjectModule that is not a
	descendant ), children, detach button, glb import as children ( split into modules ) and removal with all
	descendants. Every change is synced.
	"""

	type = ObjectModule.type

	def setParent ( self, parentUUID: str ) -> None:
		"""
		Moves the module under another one ( synced ): the new parent adds it, or the current parent
		releases it for the root.

		:param parentUUID: ObjectModule, or root UUID
		"""
		registry = self.module.registry
		if parentUUID == self.module.parent:
			return

		if parentUUID == ObjectModule.rootUUID:
			parent = registry.getModule( self.module.parent )
			if parent is not None:
				parent.removeChildren( [ self.module.UUID ], True )
		else:
			parent = registry.getModule( parentUUID )
			if parent is not None:
				parent.addChildren( [ self.module.UUID ], True )

	def detach ( self ) -> None:
		"""
		Moves the module to the root ( synced ).
		"""
		self.setParent( ObjectModule.rootUUID )

	def importSplit ( self, path: str ) -> None:
		"""
		:param path: glb file, one module per visible node, under this module ( synced )
		"""
		GLBImportController( self.module.registry ).importSplit( path, parent=self.module )

	def deleteTree ( self ) -> None:
		"""
		Removes the module and all its descendants ( synced ), the deepest ones first.
		"""
		registry = self.module.registry
		for UUID in reversed( [ self.module.UUID, *self._descendants( ) ] ):
			registry.removeModule( UUID, True )

	def draw ( self, layout ) -> None:
		super( ).draw( layout )

		folder = self.folder( layout, "Scene graph", closed=True )
		if folder is None:
			return

		registry = self.module.registry
		parentUUID = self.module.parent
		atRoot = parentUUID == ObjectModule.rootUUID

		row = folder.row( align=True )
		self.menuButton( row, "drawParentMenu", "root" if atRoot else moduleName( registry.getModule( parentUUID ), parentUUID ), icon="FILE_PARENT", tooltip="Parent of the module" )
		if not atRoot:
			self.button( row, "detach", icon="X", tooltip="Move the module to the root" )

		column = folder.column( align=True )
		children = self.module.children
		column.label( text="children:" if children else "no children" )
		for UUID in children:
			self.registry.button( column, "setActive", text=moduleName( registry.getModule( UUID ), UUID ), value=UUID, tooltip="Show this module" )

		self.fileButton( folder, "importSplit", "import glb ( split )", GLBImportController.extensions, tooltip="Import a glb file under this module, one module per node" )
		self.button( folder, "deleteTree", text="delete with children", icon="TRASH" )

	def drawParentMenu ( self, layout, value: str="" ) -> None:
		"""
		Root and every ObjectModule that is not this module or one of its descendants.

		:param layout: bpy.types.UILayout of a menu
		:param value: unused
		"""
		excluded = { self.module.UUID, *self._descendants( ) }

		self.button( layout, "setParent", text="root", value=ObjectModule.rootUUID )
		for UUID, module in self.module.registry.modules.items( ):
			if getattr( module, "isObject", False ) and UUID not in excluded:
				self.button( layout, "setParent", text=moduleName( module, UUID ), value=UUID )

	def _descendants ( self ) -> list:
		"""
		:return: UUIDs, each one after its parent
		"""
		registry = self.module.registry
		descendants = self.module.children
		for UUID in descendants: ### grows in the loop
			module = registry.getModule( UUID )
			if module is not None:
				descendants.extend( module.children )
		return descendants


GUITypes.register( ObjectGUI )
