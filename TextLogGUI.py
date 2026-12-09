from bpy.props import StringProperty

from SyncModulesPython import TextLogModule
from .GUICore import GUICore
from .GUITypes import GUITypes


class TextLogGUI ( GUICore ):
	"""
	Input to add entries, clear button, and the entries in order, each one with its author ( short id ),
	an edit and a remove button. The edited entry is shown in a field.
	"""

	type = TextLogModule.type

	fields = {
		"input": StringProperty,
		"edited": StringProperty
	}

	def __init__ ( self, module: TextLogModule, registry=None ):
		"""
		:param module: module to edit
		:param registry: GUIRegistry holding the GUI
		"""
		self._editedUUID = None ### entry shown in the edited field

		super( ).__init__( module, registry )

	@property
	def input ( self ) -> str:
		return ""

	@input.setter
	def input ( self, text: str ) -> None:
		self.module.addText( text, True )

	@property
	def edited ( self ) -> str:
		return self.module.getTextLog( self._editedUUID ).get( "text", "" ) if self._editedUUID is not None else ""

	@edited.setter
	def edited ( self, text: str ) -> None:
		if self._editedUUID is not None:
			self.module.updateText( { "UUID": self._editedUUID, "text": text }, True )

	def edit ( self, textUUID: str ) -> None:
		"""
		:param textUUID: entry shown in the edited field, again: none
		"""
		self._editedUUID = textUUID if textUUID != self._editedUUID else None

	def remove ( self, textUUID: str ) -> None:
		"""
		:param textUUID: entry removed ( synced )
		"""
		self.module.removeText( { "UUID": textUUID }, True )

	def clear ( self ) -> None:
		"""
		Removes every entry ( synced ).
		"""
		self.module.clear( True )

	def draw ( self, layout ) -> None:
		super( ).draw( layout )

		row = layout.row( align=True )
		row.prop( self.params, "input", text="", icon="ADD", placeholder="add an entry" )
		self.button( row, "clear", icon="X", tooltip="Remove every entry, for every peer" )

		folder = self.folder( layout, "Logs" )
		if folder is None:
			return

		textLogs = self.module.textLogs
		if self._editedUUID not in [ textLog[ "UUID" ] for textLog in textLogs ]:
			self._editedUUID = None

		column = folder.column( align=True )
		for textLog in textLogs:
			row = column.row( align=True )
			author = row.row( )
			author.active = False
			author.label( text=( textLog.get( "id" ) or "?" )[ :8 ], translate=False )
			if textLog[ "UUID" ] == self._editedUUID:
				row.prop( self.params, "edited", text="" )
			else:
				row.label( text=textLog[ "text" ], translate=False )
			self.button( row, "edit", icon="GREASEPENCIL", value=textLog[ "UUID" ], tooltip="Edit this entry" )
			self.button( row, "remove", icon="TRASH", value=textLog[ "UUID" ], tooltip="Remove this entry, for every peer" )
		if not textLogs:
			column.label( text="no entries" )


GUITypes.register( TextLogGUI )
