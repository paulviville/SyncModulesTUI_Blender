from bpy.props import BoolProperty

from SyncModulesPython import AvatarModule
from .GUITypes import GUITypes
from .ObjectGUI import ObjectGUI
from .utils import moduleName


class AvatarGUI ( ObjectGUI ):
	"""
	Object, plus the "Avatar" folder: one part choice per role ( none or a child of the avatar ) and one
	tracked checkbox per tracked role. Every change is synced.
	The part poses are the part transforms: edit them in the part GUIs ( overwritten by the next pose of a
	tracked role ).
	"""

	type = AvatarModule.type

	fields = { f"tracked_{ role }": BoolProperty for role in AvatarModule.trackedRoles }

	def setPart ( self, value: str ) -> None:
		"""
		:param value: "role" for none, "role UUID" to assign a child
		"""
		role, _, UUID = value.partition( " " )
		self.module.setParts( { role: UUID or None }, True )

	def draw ( self, layout ) -> None:
		super( ).draw( layout )

		folder = self.folder( layout, "Avatar" )
		if folder is None:
			return

		registry = self.module.registry
		column = folder.column( align=True )
		for role, UUID in self.module.parts.items( ):
			row = column.split( factor=0.3, align=True )
			row.label( text=role )
			self.menuButton( row, "drawPartMenu", "none" if UUID is None else moduleName( registry.getModule( UUID ), UUID ), value=role, tooltip=f"Child shown as the { role }" )

		column = folder.column( heading="tracked", align=True )
		for role in AvatarModule.trackedRoles:
			column.prop( self.params, f"tracked_{ role }", text=role )

	def drawPartMenu ( self, layout, role: str ) -> None:
		"""
		None and every child of the avatar.

		:param layout: bpy.types.UILayout of a menu
		:param role: one of AvatarModule.roles
		"""
		registry = self.module.registry
		self.button( layout, "setPart", text="none", value=role )
		for UUID in self.module.children:
			self.button( layout, "setPart", text=moduleName( registry.getModule( UUID ), UUID ), value=f"{ role } { UUID }" )

	@staticmethod
	def _trackedProperty ( role: str ) -> property:
		"""
		:param role: tracked role
		:return: property of the tracked checkbox of the role
		"""
		def get ( self ) -> bool:
			return bool( self.module.tracked[ role ] )

		def set ( self, value: bool ) -> None:
			self.module.setTracked( { role: value }, True )

		return property( get, set )


for role in AvatarModule.trackedRoles:
	setattr( AvatarGUI, f"tracked_{ role }", AvatarGUI._trackedProperty( role ) )

GUITypes.register( AvatarGUI )
