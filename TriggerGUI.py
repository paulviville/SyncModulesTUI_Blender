import time

from SyncModulesPython import TriggerModule
from .GUICore import GUICore
from .GUITypes import GUITypes


class TriggerGUI ( GUICore ):
	"""
	Trigger button, with the number of triggers seen by this GUI and the time of the last one.
	"""

	type = TriggerModule.type

	def __init__ ( self, module: TriggerModule, registry=None ):
		"""
		:param module: module to edit
		:param registry: GUIRegistry holding the GUI
		"""
		self._count = 0
		self._last = "never"

		super( ).__init__( module, registry )

	def setCallbacks ( self ) -> None:
		super( ).setCallbacks( )

		self.listen( self.module.commands.trigger, lambda data, change: self._triggered( ) )

	def trigger ( self ) -> None:
		"""
		Triggers the module ( synced ).
		"""
		self.module.trigger( True )

	def draw ( self, layout ) -> None:
		super( ).draw( layout )

		self.button( layout, "trigger", text="trigger" )
		layout.label( text=f"triggers: { self._count }" )
		layout.label( text=f"last trigger: { self._last }" )

	def _triggered ( self ) -> None:
		"""
		Counts a trigger, local or received ( not synced: each GUI counts what it saw ).
		"""
		self._count += 1
		self._last = time.strftime( "%H:%M:%S" )


GUITypes.register( TriggerGUI )
