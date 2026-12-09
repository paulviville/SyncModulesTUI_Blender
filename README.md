# SyncModulesTUI - Blender

Blender panels of [SyncModulesPython](https://github.com/paulviville/SyncModulesPython): the controls of each module, in the SyncModules tab of the 3D view sidebar ( N key ). Same role as the lil-gui SyncModulesTUI.

Blender 4.2 or later ( tested with 5.3 ). Add this repository as a submodule at the root of a client, next to `SyncModulesPython`, with the client folder in `sys.path`.

```python
from SyncModulesTUI_Blender import GUIRegistry

guiRegistry = GUIRegistry( modulesRegistry, viewsRegistry ) ### viewsRegistry: SyncModulesViews_Blender, optional
guiRegistry.setActive( moduleUUID ) ### shows the controls of a module
guiRegistry.delete( ) ### hides the panels
```

The Modules panel lists the modules, adds new ones and imports glb files ( split into modules, or in one mesh module ), the Module panel shows the controls of the active one. Selecting an object of a view in Blender makes its module active. Every change is synced.

## GUIs

Every module: label, lock, select the Blender object, delete.

| GUI | Controls |
|---|---|
| `GUICore` | nothing else |
| `ScalarGUI` | value, slider from 0 to 1 |
| `Vector3GUI` | x, y, z |
| `TextGUI` | text, sent when validated |
| `SwitchGUI` | checkbox |
| `TriggerGUI` | trigger button, trigger count and last trigger time ( seen by this GUI ) |
| `LineGUI` | origin, end |
| `TransformGUI` | translation, rotation ( same Euler angles as the JS GUI ), scale |
| `CameraGUI` | transform, fov, aspect, near, far |
| `TextLogGUI` | input, clear, entries with their author, edit and remove buttons |
| `PingGUI` | local id, ping button, one round trip line per ponger, clear ( local ) |
| `ObjectGUI` | transform, scene graph: parent, detach, children, glb import as children ( split ), delete with children |
| `OPrimitiveGUI` | object, primitive, color with alpha |
| `AvatarGUI` | object, part per role ( none or a child ), tracked per role |
| `MeshGUI` | object, glb import ( whole file ), mesh name |
| `NoteGUI` | object, one field per line ( 32 at most ), clearing a line removes it |
| `ImageGUI`, `Image360GUI` | object, image import ( png, jpg, jpeg, webp ), thumbnail, size |
| `AudioGUI` | object, audio import, file name, state, play / pause / stop, loop, volume |
| `PositionalAudioGUI` | audio, ref / max distance, rolloff, distance model, cone angles and outer gain |
| `AmbientLightGUI`, `DirectionalLightGUI`, `PointLightGUI`, `SpotLightGUI` | object, color, intensity, and target / decay, distance / penumbra, angle |

A module type without a GUI of its own uses the GUI of its closest parent type ( DisplaysModule: TransformGUI ).

Differences with the JS GUIs:
- texts, notes and log entries are sent when validated, not on each keystroke;
- Blender does not play audio: the audio controls are for the other peers, and the cone helper of the JS views is not shown;
- the thumbnail and the size of an image come from its view: none without SyncModulesViews_Blender.

## Imports

`Controllers` holds the imports, usable by any Python client ( audio: in Blender only, for the duration ):

| Controller | Does |
|---|---|
| `GLBImportController` | `importAsMesh`: whole file in one MeshModule. `importSplit`: one module per visible node under a root ObjectModule, each mesh with its own glb ( its mesh, materials and textures only ), lights as light modules. Skins, animations and cameras are left out. Unlike the JS one, Draco meshes stay compressed |
| `ImageImportController` | png, jpg, jpeg, webp, as a data URL |
| `AudioImportController` | mp3, ogg, wav, m4a, aac, flac, webm, 10 MB at most, as a data URL with its duration |

Values are those of the modules: Y up, relative to the parent. The range of a slider does not limit the typed values.

## Writing a GUI

1. extend `GUICore` or a child, set `type` to the module type;
2. declare the Blender fields in `fields` ( name -> `bpy.props` function, with its options in a `partial` ), and for each one a property of the same name: the getter reads the module, the setter calls it with `sync=True`. Strings, booleans, enums with fixed items, floats and float vectors;
3. extend `draw( layout )`, calling `super( ).draw( layout )` first, with `layout.prop( self.params, name )`, `self.folder( layout, title )`, and buttons calling a method of the GUI: `self.button`, `self.menuButton` ( popup menu ), `self.fileButton` ( file browser );
4. call `GUITypes.register( Class )` and import the file in `__init__.py`.

The panels are redrawn when the active module changes. Restart Blender after changing a GUI: its fields are registered once.
