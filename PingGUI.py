from SyncModulesPython import PingModule
from .GUICore import GUICore
from .GUITypes import GUITypes


class PingGUI ( GUICore ):
	"""
	Ping button, this instance's localUUID, and the "Pongs" folder: one line per ponger with its last round
	trip, and a clear button ( local ).
	"""

	type = PingModule.type

	def ping ( self ) -> None:
		"""
		Sends a ping ( synced ).
		"""
		self.module.ping( True )

	def clear ( self ) -> None:
		"""
		Forgets the round trips, here only.
		"""
		self.module.clearPongs( )

	def draw ( self, layout ) -> None:
		super( ).draw( layout )

		row = layout.row( )
		row.label( text=f"local id: { self.module.localUUID[ :8 ] }", translate=False )
		self.button( row, "ping", text="ping" )

		folder = self.folder( layout, "Pongs" )
		if folder is None:
			return

		pongs = self.module.pongs
		column = folder.column( align=True )
		for ponger, roundTrip in pongs.items( ):
			column.label( text=f"{ ponger[ :8 ] }: { roundTrip } ms", translate=False )
		if not pongs:
			column.label( text="no pongs" )
		self.button( folder, "clear", text="clear", icon="X", tooltip="Forget the round trips, here only" )


GUITypes.register( PingGUI )
