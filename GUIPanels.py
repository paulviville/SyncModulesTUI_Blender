"""
Blender classes of the SyncModules tab ( 3D view, sidebar ), drawn by the current GUIRegistry.

Registered once and never unregistered: Blender can crash when a panel is unregistered by one of its
own buttons. The panels are hidden without a GUIRegistry.
"""

import bpy
from bpy.props import CollectionProperty, IntProperty, StringProperty

_registry = None ### GUIRegistry shown


class ModuleItem ( bpy.types.PropertyGroup ):
	"""
	Line of the modules list. Blender lists need a collection of their own, the rest is read from the module.
	"""

	UUID: StringProperty( )


class ModulesList ( bpy.types.UIList ):
	"""
	Modules of the registry: label and type, both used by the filter of the list.
	"""

	bl_idname = "SYNCMODULES_UL_modules"

	def draw_item ( self, context, layout, data, item, icon, active_data, active_property, index=0, flt_flag=0 ) -> None:
		gui = _registry.getGUI( item.UUID ) if _registry is not None else None
		if gui is None:
			return

		row = layout.split( factor=0.5 )
		row.label( text=gui.module.label, translate=False )
		row = row.row( )
		row.active = False
		row.label( text=gui.module.type.removesuffix( "Module" ), translate=False )
		if gui.module.lock:
			row.label( icon="LOCKED" )

	def filter_items ( self, context, data, property ) -> tuple:
		"""
		:return: flags and order of the items, empty lists: all of them, in order
		"""
		name = self.filter_name.lower( )
		if name == "" or _registry is None:
			return [ ], [ ]

		flags = [ ]
		for item in getattr( data, property ):
			gui = _registry.getGUI( item.UUID )
			text = f"{ gui.module.label } { gui.module.type } { item.UUID }" if gui is not None else ""
			flags.append( self.bitflag_filter_item if name in text.lower( ) else 0 )
		return flags, [ ]


class GUIAction ( bpy.types.Operator ):
	"""Button of a SyncModules GUI"""

	### calls a method of a GUI, see GUICore.button
	bl_idname = "syncmodules.gui_action"
	bl_label = "SyncModules"
	bl_options = { "INTERNAL" }

	moduleUUID: StringProperty( )
	action: StringProperty( )
	value: StringProperty( )
	tooltip: StringProperty( )

	@classmethod
	def description ( cls, context, properties ) -> str:
		return properties.tooltip

	def execute ( self, context ) -> set:
		### the module can be removed by another peer after the button was drawn
		gui = _registry.getGUI( self.moduleUUID ) if _registry is not None else None
		if gui is None:
			return { "CANCELLED" }

		getattr( gui, self.action )( *( [ self.value ] if self.value != "" else [ ] ) )
		return { "FINISHED" }


class GUIMenu ( bpy.types.Operator ):
	"""Menu of a SyncModules GUI"""

	### calls a method of a GUI drawing a popup menu, see GUICore.menuButton
	bl_idname = "syncmodules.gui_menu"
	bl_label = "SyncModules"
	bl_options = { "INTERNAL" }

	moduleUUID: StringProperty( )
	action: StringProperty( )
	value: StringProperty( )
	tooltip: StringProperty( )

	@classmethod
	def description ( cls, context, properties ) -> str:
		return properties.tooltip

	def invoke ( self, context, event ) -> set:
		gui = _registry.getGUI( self.moduleUUID ) if _registry is not None else None
		if gui is None:
			return { "CANCELLED" }

		draw = getattr( gui, self.action )
		value = self.value
		context.window_manager.popup_menu( lambda menu, context: draw( menu.layout, value ) )
		return { "FINISHED" }

	def execute ( self, context ) -> set:
		return { "CANCELLED" }


class GUIFile ( bpy.types.Operator ):
	"""Choose a file"""

	### calls a method of a GUI with a file chosen in the file browser, see GUICore.fileButton
	bl_idname = "syncmodules.gui_file"
	bl_label = "Import"
	bl_options = { "INTERNAL" }

	moduleUUID: StringProperty( options={ "HIDDEN" } )
	action: StringProperty( options={ "HIDDEN" } )
	tooltip: StringProperty( options={ "HIDDEN" } )
	filepath: StringProperty( subtype="FILE_PATH" )
	filter_glob: StringProperty( options={ "HIDDEN" } )

	@classmethod
	def description ( cls, context, properties ) -> str:
		return properties.tooltip

	def invoke ( self, context, event ) -> set:
		context.window_manager.fileselect_add( self )
		return { "RUNNING_MODAL" }

	def execute ( self, context ) -> set:
		gui = _registry.getGUI( self.moduleUUID ) if _registry is not None else None
		if gui is None:
			return { "CANCELLED" }

		try:
			getattr( gui, self.action )( self.filepath )
		except ( OSError, ValueError ) as error:
			self.report( { "ERROR" }, str( error ) )
			return { "CANCELLED" }
		return { "FINISHED" }


class AddMenu ( bpy.types.Menu ):
	"""Add a module"""

	bl_idname = "SYNCMODULES_MT_add"
	bl_label = "Add module"

	def draw ( self, context ) -> None:
		if _registry is not None:
			_registry.drawAddMenu( self.layout )


class SidebarPanel:
	"""
	Place of the panels, shown while there is a GUIRegistry.
	"""

	bl_space_type = "VIEW_3D"
	bl_region_type = "UI"
	bl_category = "SyncModules"

	@classmethod
	def poll ( cls, context ) -> bool:
		return _registry is not None


class ModulesPanel ( SidebarPanel, bpy.types.Panel ):
	"""
	List of the modules and add menu.
	"""

	bl_idname = "SYNCMODULES_PT_modules"
	bl_label = "Modules"
	bl_order = 1

	def draw ( self, context ) -> None:
		_registry.followSelection( context.view_layer )

		windowManager = context.window_manager
		self.layout.template_list( ModulesList.bl_idname, "", windowManager, "syncModulesItems", windowManager, "syncModulesIndex", rows=6 )
		row = self.layout.row( align=True )
		row.menu( AddMenu.bl_idname, icon="ADD" )
		_registry.drawImportButtons( row )


class ModulePanel ( SidebarPanel, bpy.types.Panel ):
	"""
	Controls of the active module.
	"""

	bl_idname = "SYNCMODULES_PT_module"
	bl_label = "Module"
	bl_order = 2

	@classmethod
	def poll ( cls, context ) -> bool:
		return _registry is not None and _registry.active is not None

	def draw ( self, context ) -> None:
		self.layout.use_property_split = True
		self.layout.use_property_decorate = False
		_registry.active.draw( self.layout )


_classes = [ ModuleItem, ModulesList, GUIAction, GUIMenu, GUIFile, AddMenu, ModulesPanel, ModulePanel ]


def register ( ) -> None:
	"""
	Registers the classes in Blender, the first time only.
	"""
	if hasattr( bpy.types.WindowManager, "syncModulesItems" ):
		return

	for Class in _classes:
		bpy.utils.register_class( Class )

	bpy.types.WindowManager.syncModulesItems = CollectionProperty( type=ModuleItem, options={ "SKIP_SAVE" } )
	bpy.types.WindowManager.syncModulesIndex = IntProperty( name="Module", get=_getIndex, set=_setIndex )


def setRegistry ( registry ) -> None:
	"""
	:param registry: GUIRegistry to show, None for none. The list is emptied
	"""
	global _registry
	_registry = registry
	_items( ).clear( )


def addItem ( moduleUUID: str ) -> None:
	"""
	:param moduleUUID: module added to the list
	"""
	_items( ).add( ).UUID = moduleUUID


def removeItem ( moduleUUID: str ) -> None:
	"""
	:param moduleUUID: module removed from the list
	"""
	for i, item in enumerate( _items( ) ):
		if item.UUID == moduleUUID:
			_items( ).remove( i )
			return


def _items ( ):
	"""
	:return: Blender collection of ModuleItem
	"""
	return bpy.data.window_managers[ 0 ].syncModulesItems


def _getIndex ( windowManager ) -> int:
	"""
	:return: line of the active module, -1 if none
	"""
	if _registry is None or _registry.active is None:
		return -1

	UUID = _registry.active.module.UUID
	return next( ( i for i, item in enumerate( windowManager.syncModulesItems ) if item.UUID == UUID ), -1 )


def _setIndex ( windowManager, index: int ) -> None:
	"""
	:param index: line chosen by the user
	"""
	items = windowManager.syncModulesItems
	if _registry is not None and 0 <= index < len( items ):
		_registry.setActive( items[ index ].UUID )
