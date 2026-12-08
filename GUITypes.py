class GUITypes:
	"""
	GUI classes by module type, used by GUIRegistry to create GUIs.
	Each GUI file registers its class when imported. Not instantiated.
	"""

	_types = { } ### module type -> GUI class

	@classmethod
	def register ( cls, GUI: type ) -> type:
		"""
		Registers a GUI class under its type ( the type of the module it edits ).
		A reloaded class ( same file and name ) replaces the previous one.

		:param GUI: GUICore subclass
		:return: GUI
		:raises ValueError: if another class already uses the type
		"""
		registered = cls._types.get( GUI.type )

		if registered is not None and ( registered.__module__, registered.__qualname__ ) != ( GUI.__module__, GUI.__qualname__ ):
			raise ValueError( f"GUITypes.register: { GUI.type } is already registered by another class" )

		cls._types[ GUI.type ] = GUI
		return GUI

	@classmethod
	def get ( cls, type: str ):
		"""
		:param type: module type
		:return: GUI class, None if unknown
		"""
		return cls._types.get( type )

	@classmethod
	def has ( cls, type: str ) -> bool:
		"""
		:param type: module type
		:return: True if registered
		"""
		return type in cls._types

	@classmethod
	def getForModule ( cls, module ):
		"""
		:param module: ModuleCore
		:return: GUI class of the module type, or of its closest parent type with a GUI, None if none
		"""
		for Module in module.__class__.__mro__:
			GUI = cls._types.get( getattr( Module, "type", None ) )
			if GUI is not None:
				return GUI
		return None

	@classmethod
	def list ( cls ) -> list:
		"""
		:return: module types with a GUI
		"""
		return [ *cls._types ]
