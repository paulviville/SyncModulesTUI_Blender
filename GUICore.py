from functools import partial
from typing import Callable

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, FloatVectorProperty, PointerProperty, StringProperty

from SyncModulesPython import ModuleCore
from .GUITypes import GUITypes
from .utils import fromFloat32


class GUICore:
	"""
	Base class of the Blender GUIs: the controls of one module, drawn in the sidebar while the module
	is the active one ( GUIRegistry ). Label, lock, select and delete buttons.

	The controls have no value of their own: Blender reads and writes the properties of the GUI, which
	read and write the module. There is nothing to update when the module changes, only to redraw.

	Subclasses:

	- set `type` to the type of the module they edit,
	- declare their Blender fields in `fields`: name -> bpy.props function with its options ( partial ),
	  and for each of them a property of the same name, the setter calling the module with sync=True,
	- extend draw, calling `super( ).draw( layout )` first,
	- call `GUITypes.register( Class )` after the class and import the file in __init__.py.
	"""

	type = ModuleCore.type

	fields = {
		"label": StringProperty,
		"lock": partial( BoolProperty, description="Locked for every peer ( advisory, the module can still be changed )" )
	}

	active = None ### GUI being shown, set by GUIRegistry. The Blender fields edit this one

	def __init__ ( self, module: ModuleCore, registry=None ):
		"""
		:param module: module to edit
		:param registry: GUIRegistry holding the GUI
		"""
		self._module = module
		self._registry = registry
		self._unsubscribes = [ ]

		self._registerParams( )
		self.setCallbacks( )

	@property
	def module ( self ) -> ModuleCore:
		return self._module

	@property
	def registry ( self ):
		"""
		:return: GUIRegistry holding the GUI
		"""
		return self._registry

	@property
	def params ( self ):
		"""
		:return: bpy.types.PropertyGroup with the fields, for `layout.prop( self.params, name )`
		"""
		return getattr( bpy.data.window_managers[ 0 ], self._paramsName( ) )

	@property
	def label ( self ) -> str:
		return self._module.label

	@label.setter
	def label ( self, label: str ) -> None:
		self._module.setLabel( label, True )

	@property
	def lock ( self ) -> bool:
		return self._module.lock

	@lock.setter
	def lock ( self, lock: bool ) -> None:
		self._module.setLock( lock, True )

	def listen ( self, change: str, callback: Callable ) -> None:
		"""
		Listens to a module change until the GUI is deleted.

		:param change: one of the module commands
		:param callback: function( data, change )
		"""
		self._unsubscribes.append( self._module.setOnChange( change, callback ) )

	def setCallbacks ( self ) -> None:
		"""
		Extend in children, calling `super( ).setCallbacks( )`.
		"""
		self.listen( self._module.commands.any, lambda data, change: self._onChange( change ) )

	def draw ( self, layout ) -> None:
		"""
		Extend in children, calling `super( ).draw( layout )` first. Called at each redraw: must not
		change anything in Blender nor in the module.

		:param layout: bpy.types.UILayout of the panel
		"""
		row = layout.row( align=True )
		row.prop( self.params, "label", text="" )
		row.prop( self.params, "lock", text="", icon="LOCKED" if self.lock else "UNLOCKED" )
		if self._registry is not None:
			self._registry.drawButtons( row, self )

		column = layout.column( align=True )
		column.enabled = False
		column.label( text=self._module.type )
		column.label( text=self._module.UUID )

	def delete ( self ) -> None:
		"""
		Stops listening to the module.
		"""
		for unsubscribe in self._unsubscribes:
			unsubscribe( )
		self._unsubscribes.clear( )

	def folder ( self, layout, title: str, closed: bool=False ):
		"""
		:param layout: bpy.types.UILayout of the panel, or of another folder
		:param title: unique in the GUI, the open state is shared by every module
		:param closed: closed the first time
		:return: bpy.types.UILayout of the content, None while closed
		"""
		header, body = layout.panel( f"syncModules{ title }", default_closed=closed )
		header.label( text=title )
		return body

	def button ( self, layout, action: str, text: str="", icon: str="NONE", value: str="", tooltip: str="" ) -> None:
		"""
		:param layout: bpy.types.UILayout
		:param action: name of the method called by the button
		:param text: text of the button
		:param icon: Blender icon
		:param value: argument of the method, called without argument if empty
		:param tooltip: text shown when hovering, text if empty
		"""
		button = layout.operator( "syncmodules.gui_action", text=text, icon=icon )
		button.moduleUUID = self._module.UUID
		button.action = action
		button.value = value
		button.tooltip = tooltip or text

	def menuButton ( self, layout, action: str, text: str, icon: str="NONE", value: str="", tooltip: str="" ) -> None:
		"""
		Button opening a menu.

		:param layout: bpy.types.UILayout
		:param action: name of the method drawing the menu: function( layout, value )
		:param text: text of the button, the current choice
		:param icon: Blender icon
		:param value: argument of the method
		:param tooltip: text shown when hovering
		"""
		button = layout.operator( "syncmodules.gui_menu", text=text, icon=icon )
		button.moduleUUID = self._module.UUID
		button.action = action
		button.value = value
		button.tooltip = tooltip

	def fileButton ( self, layout, action: str, text: str, extensions: tuple, icon: str="FILEBROWSER", tooltip: str="" ) -> None:
		"""
		Button opening the Blender file browser.

		:param layout: bpy.types.UILayout
		:param action: name of the method called with the chosen file path. A ValueError is shown to the user
		:param text: text of the button
		:param extensions: accepted extensions, ex: ( ".png", ".jpg" )
		:param icon: Blender icon
		:param tooltip: text shown when hovering, text if empty
		"""
		button = layout.operator( "syncmodules.gui_file", text=text, icon=icon )
		button.moduleUUID = self._module.UUID
		button.action = action
		button.filter_glob = ";".join( f"*{ extension }" for extension in extensions )
		button.tooltip = tooltip or text

	@staticmethod
	def redraw ( ) -> None:
		"""
		Asks Blender to draw the sidebars again.
		"""
		for window in bpy.data.window_managers[ 0 ].windows:
			for area in window.screen.areas:
				if area.type == "VIEW_3D":
					for region in area.regions:
						if region.type == "UI":
							region.tag_redraw( )

	def _onChange ( self, change: str ) -> None:
		"""
		Redraws if the change can be seen: labels are shown by the list and by other GUIs.

		:param change: one of the module commands
		"""
		if self is GUICore.active or change == self._module.commands.setLabel:
			self.redraw( )

	@classmethod
	def _paramsName ( cls ) -> str:
		"""
		:return: name of the fields in bpy.types.WindowManager, not affected by undo
		"""
		return f"syncModules{ cls.__name__ }"

	@classmethod
	def _registerParams ( cls ) -> None:
		"""
		Registers the fields of the class in Blender, with those of its parents. Once per class.
		"""
		if hasattr( bpy.types.WindowManager, cls._paramsName( ) ):
			return

		fields = { }
		for Class in reversed( cls.__mro__ ):
			fields.update( vars( Class ).get( "fields", { } ) )

		Params = type( f"SyncModules{ cls.__name__ }", ( bpy.types.PropertyGroup, ), {
			"__annotations__": { name: GUICore._newField( name, field ) for name, field in fields.items( ) }
		} )
		bpy.utils.register_class( Params )
		setattr( bpy.types.WindowManager, cls._paramsName( ), PointerProperty( type=Params, options={ "SKIP_SAVE" } ) )

	@staticmethod
	def _newField ( name: str, field: Callable ):
		"""
		Blender property reading and writing the property of the same name of the active GUI.
		Setting the value already shown does nothing.

		:param name: name of the field
		:param field: bpy.props function, or a partial of it
		:return: Blender property
		"""
		Property = getattr( field, "func", field )
		options = getattr( field, "keywords", { } )
		enum = [ item[ 0 ] for item in options.get( "items", [ ] ) ]

		default = {
			StringProperty: "",
			BoolProperty: False,
			EnumProperty: 0,
			FloatProperty: 0,
			FloatVectorProperty: [ 0 ] * options.get( "size", 3 )
		}[ Property ]

		def get ( params ):
			### no active GUI, or not one with this field: read by something else than draw
			value = getattr( GUICore.active, name, None )
			if value is None:
				return default
			return enum.index( value ) if Property is EnumProperty else value

		def set ( params, value ) -> None:
			gui = GUICore.active
			if not hasattr( gui, name ):
				return

			current = getattr( gui, name )
			if Property is EnumProperty:
				value = enum[ value ]
			elif Property is FloatProperty:
				value = fromFloat32( value, current )
			elif Property is FloatVectorProperty:
				value = [ fromFloat32( *values ) for values in zip( value, current ) ]

			if value != current:
				setattr( gui, name, value )

		return field( **{ "name": name, **options, "get": get, "set": set } )


GUITypes.register( GUICore )
