from bpy.props import StringProperty

from SyncModulesPython import NoteModule
from .GUITypes import GUITypes
from .ObjectGUI import ObjectGUI

MAX_LINES = 32 ### lines that can be edited, the next ones are shown only


class NoteGUI ( ObjectGUI ):
	"""
	Object, plus the "Note" folder: one field per line of the text, and an empty one to add a line.
	Clearing a line removes it. Each line is sent when validated ( the JS text area sends each keystroke ).
	"""

	type = NoteModule.type

	fields = { f"line{ i }": StringProperty for i in range( MAX_LINES ) }

	@property
	def lines ( self ) -> list:
		return self.module.text.split( "\n" ) if self.module.text else [ ]

	def setLine ( self, index: int, line: str ) -> None:
		"""
		:param index: line, the one after the last adds a line
		:param line: new text, can hold line breaks. Empty: removes the line
		"""
		lines = self.lines
		if index < len( lines ):
			lines[ index:index + 1 ] = [ line ] if line != "" else [ ]
		elif line != "":
			lines.append( line )
		self.module.updateText( "\n".join( lines ), True )

	def clear ( self ) -> None:
		"""
		Removes the text ( synced ).
		"""
		self.module.updateText( "", True )

	def draw ( self, layout ) -> None:
		super( ).draw( layout )

		folder = self.folder( layout, "Note" )
		if folder is None:
			return

		lines = self.lines
		column = folder.column( align=True )
		for i in range( min( len( lines ) + 1, MAX_LINES ) ):
			column.prop( self.params, f"line{ i }", text="" )
		for line in lines[ MAX_LINES: ]:
			column.label( text=line, translate=False )
		self.button( folder, "clear", text="clear", icon="X" )

	@staticmethod
	def _lineProperty ( index: int ) -> property:
		"""
		:param index: line
		:return: property of the line field, "" after the last line
		"""
		def get ( self ) -> str:
			lines = self.lines
			return lines[ index ] if index < len( lines ) else ""

		def set ( self, line: str ) -> None:
			self.setLine( index, line )

		return property( get, set )


for i in range( MAX_LINES ):
	setattr( NoteGUI, f"line{ i }", NoteGUI._lineProperty( i ) )

GUITypes.register( NoteGUI )
