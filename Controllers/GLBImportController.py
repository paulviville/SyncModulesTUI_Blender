import json
import math
import struct
from pathlib import Path

from .utils import readFile, toDataURL

GLB_TYPE = "model/gltf-binary"
LIGHTS = "KHR_lights_punctual"
DRACO = "KHR_draco_mesh_compression"

### glTF lights shine along their local -Z, the spot light modules along their local -Y: +90° around X
SPOT_ROTATION = [ math.sqrt( 0.5 ), 0, 0, math.sqrt( 0.5 ) ]
IDENTITY_ROTATION = [ 0, 0, 0, 1 ]

### glTF light type -> module type
LIGHT_TYPES = {
	"point": "PointLightModule",
	"spot": "SpotLightModule",
	"directional": "DirectionalLightModule"
}


class GLBImportController:
	"""
	Imports glb files into modules ( synced ), same result as the JS GLBImportController:

	- importAsMesh: the whole file in one MeshModule,
	- importSplit: one module per visible node, under a root ObjectModule: ObjectModule for empty / group
	  nodes, MeshModule for meshes ( each with its own glb, holding only that node's mesh, materials and
	  textures: shared data is repeated ), light modules for KHR_lights_punctual.

	Skins ( shown as static meshes in bind pose ), bones, animations and cameras are left out, nodes with
	nothing visible below them are dropped. Unlike the JS one, Draco meshes stay compressed.
	"""

	extensions = ( ".glb", )

	def __init__ ( self, registry ):
		"""
		:param registry: ModulesRegistry, for created modules
		"""
		self._registry = registry

	def importAsMesh ( self, path: str, module=None, parent=None, label: str=None ):
		"""
		Whole file in one MeshModule ( synced ).

		:param path: glb file
		:param module: MeshModule, created if omitted
		:param parent: ObjectModule, for a created module
		:param label: for a created module, file name if omitted
		:return: module
		:raises ValueError: if the file is not a glb
		"""
		name = Path( path ).name
		content = readFile( path )
		GLB.read( content, name )

		if module is None:
			module = self._registry.addModule( "MeshModule", sync=True, label=label or name )
			if parent is not None:
				parent.addChildren( [ module.UUID ], True )

		module.setData( { "name": name, "type": GLB_TYPE, "data": toDataURL( content, GLB_TYPE ) }, True )
		return module

	def importSplit ( self, path: str, parent=None, label: str=None ):
		"""
		One module per visible node, under a root ObjectModule ( synced ).

		:param path: glb file
		:param parent: ObjectModule
		:param label: root label, file name if omitted
		:return: root ObjectModule
		:raises ValueError: if the file is not a glb
		"""
		name = Path( path ).name
		glb = GLB( readFile( path ), name, Path( path ).parent )

		root = self._registry.addModule( "ObjectModule", sync=True, label=label or name )
		if parent is not None:
			parent.addChildren( [ root.UUID ], True )

		children = [ self._createModule( node, glb, name ) for node in glb.rootNodes( ) ]
		root.addChildren( [ child.UUID for child in children ], True )
		return root

	def _createModule ( self, node: dict, glb, fileName: str ):
		"""
		Creates the module of an import node, then its children ( synced ).

		:param node: from GLB.rootNodes
		:param glb: GLB of the file
		:param fileName: for the mesh names
		:return: module
		"""
		light = node.get( "light" )
		type = LIGHT_TYPES[ light[ "type" ] ] if light is not None else "MeshModule" if node[ "mesh" ] else "ObjectModule"
		module = self._registry.addModule( type, sync=True, label=node[ "name" ] )

		module.updateTransform( node[ "transform" ], True )

		if light is not None:
			self._setLight( module, light )

		if node[ "mesh" ]:
			module.setData( {
				"name": f"{ fileName } - { node[ 'name' ] }",
				"type": GLB_TYPE,
				"data": toDataURL( glb.exportNode( node[ "node" ] ), GLB_TYPE )
			}, True )

		children = [ self._createModule( child, glb, fileName ) for child in node[ "children" ] ]
		if children:
			module.addChildren( [ child.UUID for child in children ], True )

		return module

	@staticmethod
	def _setLight ( module, light: dict ) -> None:
		"""
		Light parameters, glTF -> modules ( synced ). Intensities are in the same units ( candela, lux ) as
		the modules.

		:param module: light module
		:param light: KHR_lights_punctual light
		"""
		module.setColor( light.get( "color", [ 1, 1, 1 ] ), True )
		module.setIntensity( light.get( "intensity", 1 ), True )

		if light[ "type" ] in ( "point", "spot" ):
			module.setDistance( light.get( "range", 0 ), True )
			module.setDecay( 2, True )

		if light[ "type" ] == "spot":
			spot = light.get( "spot", { } )
			inner = spot.get( "innerConeAngle", 0 )
			outer = spot.get( "outerConeAngle", math.pi / 4 )
			module.setAngle( outer, True )
			module.setPenumbra( 1 - inner / outer if outer > 0 else 0, True )

		if light[ "type" ] == "directional":
			module.setTarget( [ 0, 0, -1 ], True )


class GLB:
	"""
	glb file: glTF JSON and buffers, and glb files holding a single node.
	"""

	def __init__ ( self, content: bytes, name: str, folder: Path=None ):
		"""
		:param content: glb file
		:param name: file name, for errors
		:param folder: of the file, for buffers in other files
		:raises ValueError: if not a glb
		"""
		self._json, binary = GLB.read( content, name )
		self._buffers = [ ]
		for buffer in self._json.get( "buffers", [ ] ):
			uri = buffer.get( "uri" )
			if uri is None:
				self._buffers.append( binary )
			elif uri.startswith( "data:" ):
				import base64
				self._buffers.append( base64.b64decode( uri.split( ",", 1 )[ 1 ] ) )
			else:
				self._buffers.append( ( folder / uri ).read_bytes( ) )

	@staticmethod
	def read ( content: bytes, name: str ) -> tuple:
		"""
		:param content: glb file
		:param name: file name, for errors
		:return: ( glTF JSON, binary chunk or b"" )
		:raises ValueError: if not a glb
		"""
		if len( content ) < 20 or content[ :4 ] != b"glTF":
			raise ValueError( f"{ name }: not a glb file" )

		length, = struct.unpack_from( "<I", content, 12 )
		gltf = json.loads( content[ 20:20 + length ] )

		binary = b""
		offset = 20 + length
		if len( content ) >= offset + 8:
			binaryLength, = struct.unpack_from( "<I", content, offset )
			binary = content[ offset + 8:offset + 8 + binaryLength ]
		return gltf, binary

	def rootNodes ( self ) -> list:
		"""
		Visible part of the scene graph.

		:return: import nodes `{ node?: index, name, transform, mesh: bool, light?, children }`
		"""
		gltf = self._json
		scenes = gltf.get( "scenes", [ ] )
		scene = scenes[ gltf.get( "scene", 0 ) ] if scenes else { }
		nodes = [ self._buildNode( index ) for index in scene.get( "nodes", [ ] ) ]
		return [ node for node in nodes if node is not None ]

	def exportNode ( self, index: int ) -> bytes:
		"""
		glb holding only one node, at the origin, with its mesh, materials and textures. Children, skin,
		camera, light and animations are left out.

		:param index: node index
		:return: glb file
		"""
		source = self._json
		mesh = source[ "meshes" ][ source[ "nodes" ][ index ][ "mesh" ] ]
		output = Export( source, self._buffers )

		primitives = [ ]
		for primitive in mesh[ "primitives" ]:
			exported = { key: value for key, value in primitive.items( ) if key not in ( "extensions", "material" ) }
			exported[ "attributes" ] = { name: output.accessor( accessor ) for name, accessor in primitive[ "attributes" ].items( ) }
			if "indices" in primitive:
				exported[ "indices" ] = output.accessor( primitive[ "indices" ] )
			if "targets" in primitive:
				exported[ "targets" ] = [ { name: output.accessor( accessor ) for name, accessor in target.items( ) } for target in primitive[ "targets" ] ]
			if "material" in primitive:
				exported[ "material" ] = output.material( primitive[ "material" ] )

			draco = primitive.get( "extensions", { } ).get( DRACO )
			if draco is not None:
				exported[ "extensions" ] = { DRACO: { **draco, "bufferView": output.bufferView( draco[ "bufferView" ] ) } }
			primitives.append( exported )

		node = { "mesh": 0 }
		if "name" in source[ "nodes" ][ index ]:
			node[ "name" ] = source[ "nodes" ][ index ][ "name" ]
		output.json[ "meshes" ] = [ { **{ key: value for key, value in mesh.items( ) if key not in ( "primitives", "extensions" ) }, "primitives": primitives } ]
		output.json[ "nodes" ] = [ node ]
		output.json[ "scenes" ] = [ { "nodes": [ 0 ] } ]
		output.json[ "scene" ] = 0
		return output.write( )

	def _buildNode ( self, index: int ):
		"""
		:param index: node index
		:return: import node of the node subtree, None if nothing visible ( bones, cameras, empty nodes )
		"""
		node = self._json[ "nodes" ][ index ]
		children = [ self._buildNode( child ) for child in node.get( "children", [ ] ) ]
		children = [ child for child in children if child is not None ]

		mesh = "mesh" in node
		light = self._light( node )
		if not mesh and light is None and not children:
			return None

		meshName = self._json[ "meshes" ][ node[ "mesh" ] ].get( "name" ) if mesh else None
		importNode = {
			"node": index,
			"name": node.get( "name" ) or meshName or f"node { index }",
			"transform": GLB._transform( node ),
			"mesh": mesh,
			"children": children
		}

		if light is not None:
			spotRotation = SPOT_ROTATION if light[ "type" ] == "spot" else IDENTITY_ROTATION
			if not mesh and not children:
				### the node is the light
				importNode[ "light" ] = light
				importNode[ "transform" ][ "rotation" ] = multiplyQuaternions( importNode[ "transform" ][ "rotation" ], spotRotation )
			else:
				### rotating the node would rotate its mesh and children: the light is a child
				children.append( {
					"name": light.get( "name" ) or f"{ importNode[ 'name' ] } light",
					"transform": { "translation": [ 0, 0, 0 ], "rotation": spotRotation, "scale": [ 1, 1, 1 ] },
					"mesh": False,
					"light": light,
					"children": [ ]
				} )

		return importNode

	def _light ( self, node: dict ):
		"""
		:param node: glTF node
		:return: KHR_lights_punctual light, None if none or unknown type
		"""
		reference = node.get( "extensions", { } ).get( LIGHTS )
		if reference is None:
			return None

		lights = self._json.get( "extensions", { } ).get( LIGHTS, { } ).get( "lights", [ ] )
		light = lights[ reference[ "light" ] ] if reference[ "light" ] < len( lights ) else None
		return light if light is not None and light.get( "type" ) in LIGHT_TYPES else None

	@staticmethod
	def _transform ( node: dict ) -> dict:
		"""
		:param node: glTF node, with translation / rotation / scale or a matrix
		:return: `{ translation, rotation, scale }`
		"""
		if "matrix" in node:
			from mathutils import Matrix
			m = node[ "matrix" ]
			translation, rotation, scale = Matrix( [ m[ row::4 ] for row in range( 4 ) ] ).decompose( )
			return {
				"translation": [ *translation ],
				"rotation": [ rotation.x, rotation.y, rotation.z, rotation.w ],
				"scale": [ *scale ]
			}

		return {
			"translation": [ *node.get( "translation", [ 0, 0, 0 ] ) ],
			"rotation": [ *node.get( "rotation", IDENTITY_ROTATION ) ],
			"scale": [ *node.get( "scale", [ 1, 1, 1 ] ) ]
		}


class Export:
	"""
	glTF being written: copies what it is asked for from a source, each item once, with new indices.
	"""

	def __init__ ( self, source: dict, buffers: list ):
		"""
		:param source: glTF JSON
		:param buffers: content of the source buffers
		"""
		self._source = source
		self._buffers = buffers
		self._binary = bytearray( )
		self._copied = { } ### ( array name, source index ) -> index
		self.json = { "asset": { "version": "2.0", "generator": "SyncModulesTUI_Blender" } }

	def accessor ( self, index: int ) -> int:
		"""
		:param index: source accessor
		:return: exported accessor
		"""
		def copy ( accessor: dict ) -> dict:
			accessor = { **accessor }
			if "bufferView" in accessor:
				accessor[ "bufferView" ] = self.bufferView( accessor[ "bufferView" ] )
			if "sparse" in accessor:
				sparse = accessor[ "sparse" ]
				accessor[ "sparse" ] = {
					**sparse,
					"indices": { **sparse[ "indices" ], "bufferView": self.bufferView( sparse[ "indices" ][ "bufferView" ] ) },
					"values": { **sparse[ "values" ], "bufferView": self.bufferView( sparse[ "values" ][ "bufferView" ] ) }
				}
			return accessor

		return self._copy( "accessors", index, copy )

	def bufferView ( self, index: int ) -> int:
		"""
		:param index: source buffer view, its bytes are copied in the binary chunk
		:return: exported buffer view
		"""
		def copy ( bufferView: dict ) -> dict:
			start = bufferView.get( "byteOffset", 0 )
			content = self._buffers[ bufferView[ "buffer" ] ][ start:start + bufferView[ "byteLength" ] ]
			self._binary += b"\0" * ( -len( self._binary ) % 4 )
			offset = len( self._binary )
			self._binary += content
			return { **bufferView, "buffer": 0, "byteOffset": offset }

		return self._copy( "bufferViews", index, copy )

	def material ( self, index: int ) -> int:
		"""
		:param index: source material, with its textures ( extensions included )
		:return: exported material
		"""
		def copy ( value, key: str="" ):
			if isinstance( value, dict ):
				value = { name: copy( item, name ) for name, item in value.items( ) }
				### textureInfo: baseColorTexture, normalTexture, clearcoatTexture ...
				if key.endswith( "Texture" ) and "index" in value:
					value[ "index" ] = self.texture( value[ "index" ] )
				return value
			if isinstance( value, list ):
				return [ copy( item ) for item in value ]
			return value

		return self._copy( "materials", index, copy )

	def texture ( self, index: int ) -> int:
		"""
		:param index: source texture, with its sampler and images ( extensions included: webp, basisu ... )
		:return: exported texture
		"""
		def copy ( texture: dict ) -> dict:
			texture = { **texture }
			if "sampler" in texture:
				texture[ "sampler" ] = self._copy( "samplers", texture[ "sampler" ], lambda sampler: { **sampler } )
			if "source" in texture:
				texture[ "source" ] = self.image( texture[ "source" ] )
			if "extensions" in texture:
				texture[ "extensions" ] = {
					name: { **extension, "source": self.image( extension[ "source" ] ) } if "source" in extension else extension
					for name, extension in texture[ "extensions" ].items( )
				}
			return texture

		return self._copy( "textures", index, copy )

	def image ( self, index: int ) -> int:
		"""
		:param index: source image
		:return: exported image
		"""
		def copy ( image: dict ) -> dict:
			image = { **image }
			if "bufferView" in image:
				image[ "bufferView" ] = self.bufferView( image[ "bufferView" ] )
			return image

		return self._copy( "images", index, copy )

	def write ( self ) -> bytes:
		"""
		:return: glb file, with the extensions used by what was copied
		"""
		if self._binary:
			self.json[ "buffers" ] = [ { "byteLength": len( self._binary ) } ]

		used = Export._extensions( self.json ) & set( self._source.get( "extensionsUsed", [ ] ) )
		if used:
			self.json[ "extensionsUsed" ] = sorted( used )
		required = used & set( self._source.get( "extensionsRequired", [ ] ) )
		if required:
			self.json[ "extensionsRequired" ] = sorted( required )

		text = json.dumps( self.json, separators=( ",", ":" ) ).encode( )
		text += b" " * ( -len( text ) % 4 )
		binary = bytes( self._binary ) + b"\0" * ( -len( self._binary ) % 4 )

		chunks = struct.pack( "<I4s", len( text ), b"JSON" ) + text
		if binary:
			chunks += struct.pack( "<I4s", len( binary ), b"BIN\0" ) + binary
		return struct.pack( "<4sII", b"glTF", 2, 12 + len( chunks ) ) + chunks

	def _copy ( self, array: str, index: int, copy ) -> int:
		"""
		:param array: name of the glTF array
		:param index: source index
		:param copy: function( source item ) -> exported item
		:return: exported index, the item is copied the first time only
		"""
		key = ( array, index )
		if key not in self._copied:
			items = self.json.setdefault( array, [ ] )
			self._copied[ key ] = len( items )
			items.append( None ) ### reserved before copying
			items[ self._copied[ key ] ] = copy( self._source[ array ][ index ] )
		return self._copied[ key ]

	@staticmethod
	def _extensions ( value ) -> set:
		"""
		:param value: glTF JSON, or part of it
		:return: names of the extensions found in it
		"""
		if isinstance( value, dict ):
			names = set( value.get( "extensions", { } ) )
			for item in value.values( ):
				names |= Export._extensions( item )
			return names
		if isinstance( value, list ):
			return set( ).union( *( Export._extensions( item ) for item in value ) )
		return set( )


def multiplyQuaternions ( a: list, b: list ) -> list:
	"""
	:param a: quaternion [ x, y, z, w ]
	:param b: quaternion [ x, y, z, w ]
	:return: a * b ( b applied first )
	"""
	ax, ay, az, aw = a
	bx, by, bz, bw = b
	return [
		aw * bx + ax * bw + ay * bz - az * by,
		aw * by - ax * bz + ay * bw + az * bx,
		aw * bz + ax * by - ay * bx + az * bw,
		aw * bw - ax * bx - ay * by - az * bz
	]
