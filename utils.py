"""
Helpers shared by the GUIs.
"""

import ctypes
from functools import partial

from bpy.props import FloatProperty, FloatVectorProperty

### fields, see GUICore. soft_min and soft_max: range of the sliders, other values can be typed
number = partial( FloatProperty, step=1, precision=3 )
vector3 = partial( FloatVectorProperty, size=3, subtype="XYZ", soft_min=-10, soft_max=10, step=1, precision=3 )
color = partial( FloatVectorProperty, subtype="COLOR", min=0, max=1 )


def fromFloat32 ( value: float, current: float ) -> float:
	"""
	Blender fields are 32 bits floats: 0.1 comes back as 0.10000000149011612.

	:param value: value of a field
	:param current: value of the module, before the change
	:return: current if the field still shows it, otherwise the shortest number shown as value
	"""
	if ctypes.c_float( current ).value == value:
		return current

	for digits in range( 6, 9 ):
		short = float( f"{ value:.{ digits }g}" )
		if ctypes.c_float( short ).value == value:
			return short
	return value


def moduleName ( module, UUID: str ) -> str:
	"""
	:param module: ModuleCore, None if unknown
	:param UUID: module UUID
	:return: label and short UUID, labels are not unique
	"""
	return f"{ module.label if module is not None else '?' } ( { UUID[ :8 ] } )"
