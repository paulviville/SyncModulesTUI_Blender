import bpy

from SyncModulesPython import ModulesRegistry, ModuleTypes
from . import GUIPanels
from .GUICore import GUICore
from .GUITypes import GUITypes
from .Controllers.GLBImportController import GLBImportController


class GUIRegistry ( GUICore ):
	"""
	GUIs of the modules of a ModulesRegistry, in the SyncModules tab of the 3D view sidebar: the list
	of the modules, and the controls of the active one.
	One GUI per module, created and removed with it. The GUI class comes from GUITypes ( the module type
	or its closest parent type ).

	A module becomes active when chosen in the list, or when an object of its view is selected in Blender.
	Only one GUIRegistry is shown at a time, the last one created.
	"""

	type = ModulesRegistry.type

	def __init__ ( self, module: ModulesRegistry, viewsRegistry=None ):
		"""
		:param module: registry to edit
		:param viewsRegistry: ViewsRegistry of the same modules, links the modules and the Blender objects
		"""
		super( ).__init__( module )

		self._viewsRegistry = viewsRegistry
		self._guis = { } ### module UUID -> GUI
		self._selectedObjects = { } ### view layer -> active object when last drawn, addresses

		GUIPanels.register( )
		GUIPanels.setRegistry( self )

		for UUID in module.modulesList:
			if UUID != module.UUID:
				self._addModuleGUI( { "UUID": UUID } )

		self.redraw( )

	def setCallbacks ( self ) -> None:
		super( ).setCallbacks( )

		self.listen( self.module.commands.addModule, lambda data, change: self._addModuleGUI( data ) )
		self.listen( self.module.commands.removeModule, lambda data, change: self._removeModuleGUI( data ) )

	@property
	def active ( self ):
		"""
		:return: GUI of the active module, None if none
		"""
		return GUICore.active

	def setActive ( self, moduleUUID: str ) -> None:
		"""
		:param moduleUUID: module to show, None for none
		"""
		GUICore.active = self._guis.get( moduleUUID )
		self.redraw( )

	def getGUI ( self, moduleUUID: str ):
		"""
		:param moduleUUID: module UUID
		:return: GUI, this one for the registry, None if unknown
		"""
		return self if moduleUUID == self.module.UUID else self._guis.get( moduleUUID )

	def delete ( self ) -> None:
		"""
		Removes every GUI, the panels are hidden.
		"""
		for UUID in [ *self._guis ]:
			self._removeModuleGUI( { "UUID": UUID } )

		super( ).delete( )
		GUIPanels.setRegistry( None )
		self.redraw( )

	def addModule ( self, type: str ) -> None:
		"""
		Adds a module ( synced ) and makes it active.

		:param type: registered module type
		"""
		self.setActive( self.module.addModule( type, sync=True ).UUID )

	def removeModule ( self, moduleUUID: str ) -> None:
		"""
		Removes a module ( synced ).

		:param moduleUUID: module UUID
		"""
		self.module.removeModule( moduleUUID, True )

	def selectObject ( self, moduleUUID: str ) -> None:
		"""
		Selects the Blender object of a module, and only it.

		:param moduleUUID: module UUID
		"""
		object = self._getObject( moduleUUID )
		objects = bpy.context.view_layer.objects
		if object is None or object.name not in objects:
			return

		for selected in objects.selected[ : ]:
			selected.select_set( False )
		object.select_set( True )
		objects.active = object

	def drawButtons ( self, layout, gui: GUICore ) -> None:
		"""
		Select and delete buttons of a module.

		:param layout: bpy.types.UILayout
		:param gui: GUI of the module
		"""
		UUID = gui.module.UUID

		if self._getObject( UUID ) is not None:
			row = layout.row( align=True )
			row.enabled = bpy.context.mode == "OBJECT"
			self.button( row, "selectObject", icon="RESTRICT_SELECT_OFF", value=UUID, tooltip="Select the object of the module" )
		self.button( layout, "removeModule", icon="TRASH", value=UUID, tooltip="Delete the module, for every peer" )

	def drawAddMenu ( self, layout ) -> None:
		"""
		One entry per module type.

		:param layout: bpy.types.UILayout of a menu
		"""
		for type in sorted( ModuleTypes.list( ) ):
			if type != GUICore.type:
				self.button( layout, "addModule", text=type, value=type, tooltip=f"Add a { type }, for every peer" )

	def drawImportButtons ( self, layout ) -> None:
		"""
		glb import at the root, split or in one mesh.

		:param layout: bpy.types.UILayout
		"""
		self.fileButton( layout, "importSplit", "", GLBImportController.extensions, icon="OUTLINER", tooltip="Import a glb file, one module per node" )
		self.fileButton( layout, "importAsMesh", "", GLBImportController.extensions, icon="IMPORT", tooltip="Import a glb file in one mesh module" )

	def importSplit ( self, path: str ) -> None:
		"""
		:param path: glb file, one module per visible node, at the root ( synced )
		"""
		self.setActive( GLBImportController( self.module ).importSplit( path ).UUID )

	def importAsMesh ( self, path: str ) -> None:
		"""
		:param path: glb file, in a new mesh module at the root ( synced )
		"""
		self.setActive( GLBImportController( self.module ).importAsMesh( path ).UUID )

	def getView ( self, moduleUUID: str ):
		"""
		:param moduleUUID: module UUID
		:return: view of the module ( SyncModulesViews_Blender ), None if none
		"""
		return self._viewsRegistry.getView( moduleUUID ) if self._viewsRegistry is not None else None

	def followSelection ( self, viewLayer ) -> None:
		"""
		Makes active the module of the active Blender object, when that object changed. Called when
		drawing: Blender draws the sidebar again when the selection changes.

		:param viewLayer: bpy.types.ViewLayer
		"""
		object = viewLayer.objects.active
		address = object.as_pointer( ) if object is not None else None
		if self._selectedObjects.get( viewLayer.as_pointer( ) ) == address:
			return
		self._selectedObjects[ viewLayer.as_pointer( ) ] = address

		if object is None or self._viewsRegistry is None:
			return

		collections = object.users_collection
		for UUID, gui in self._guis.items( ):
			view = self._viewsRegistry.getView( UUID )
			if view is not None and view.collection in collections:
				GUICore.active = gui
				return

	def _getObject ( self, moduleUUID: str ):
		"""
		:param moduleUUID: module UUID
		:return: bpy.types.Object of the module view, None if none
		"""
		view = self.getView( moduleUUID )
		return view.root if view is not None else None

	def _addModuleGUI ( self, moduleData: dict ) -> None:
		"""
		:param moduleData: `{ UUID }`
		"""
		UUID = moduleData[ "UUID" ]
		module = self.module.getModule( UUID )
		if module is None or UUID in self._guis:
			return

		GUI = GUITypes.getForModule( module )
		self._guis[ UUID ] = GUI( module, self )
		GUIPanels.addItem( UUID )
		self.redraw( )

	def _removeModuleGUI ( self, moduleData: dict ) -> None:
		"""
		:param moduleData: `{ UUID }`
		"""
		gui = self._guis.pop( moduleData[ "UUID" ], None )
		if gui is None:
			return

		if gui is GUICore.active:
			GUICore.active = None
		gui.delete( )
		GUIPanels.removeItem( moduleData[ "UUID" ] )
		self.redraw( )


GUITypes.register( GUIRegistry )
