import base64
from pathlib import Path


def readFile ( path: str, maxSize: int=None ) -> bytes:
	"""
	:param path: file path, Blender relative paths ( // ) included
	:param maxSize: largest size accepted, in bytes, None for any
	:return: content
	:raises ValueError: if the file is larger than maxSize
	:raises OSError: if the file cannot be read
	"""
	if path.startswith( "//" ):
		import bpy
		path = bpy.path.abspath( path )

	file = Path( path )
	if maxSize is not None and file.stat( ).st_size > maxSize:
		size = lambda bytes: f"{ bytes / 1024 / 1024:.1f} MB"
		raise ValueError( f"{ file.name }: { size( file.stat( ).st_size ) }, more than { size( maxSize ) }" )
	return file.read_bytes( )


def toDataURL ( content: bytes, mimeType: str ) -> str:
	"""
	:param content: file content
	:param mimeType: ex: image/png
	:return: base64 data URL
	"""
	return f"data:{ mimeType };base64,{ base64.b64encode( content ).decode( 'ascii' ) }"
