An alternative to the Photoshop TyperTools plugin for GIMP 3.

## Usage

This is obviously still in development, but it's technically already somewhat usable. If you wanna try, here's how to:

1. Open your GIMP plugin folder. If you don't know where it is, you can check within GIMP: `Edit` > `Preferences` >
  `Folders` > `Plugins`
1. Create a folder called `gimp-typertools` and put the `gimp-typertools.py` file from this repo into it.
1. Restart GIMP - there should be a new `TyperTools...` entry in the `Tools` menu now.
1. Paste all the speech bubble text into the text field at the bottom
1. Select the line you want to insert in the text field, then select the speech bubble in your image (using any
   selection tool you want - fuzzy, lasso, rectangle, circle...)
1. Hit the `Insert highlighted line as text layer` button - and done. Repeat previous step for every speech bubble!

### Current differences

- If you switch images keeping the TyperTools dialog open, text will still be inserted into the previous image. You'll
  have to close and reopen the dialog when you move to another image.
  - This will be fixed when GIMP 3.3 releases.

## Development

### TODO

- [ ] Feature parity with original TyperTools
	- [x] Text layer creation
		- [x] Create text box at selection area
		- [x] Set text color to black
		- [x] Vertically center (parasite)
		- [x] Add text layer in selected group/above selected layer
	- [x] Dialog
		- [x] Buttons to create text layer without closing
		- [x] Textarea to enter desired text
		- [x] Can select line to insert
		- [~] Insert into currently active image instead of image where dialog was opened (see issues below)
	- [ ] Text styling (font, size, outline)
		- [ ] Copy styles from existing layers
		- [ ] Create new styles
		- [ ] Select style for text layer creation
	- [ ] Adjusting existing text layers
		- [ ] Apply style if selection changed
		- [ ] Allow replacing text with different line
	- [ ] Automatic line categorization
		- [ ] Skip empty lines
		- [ ] Allow defining comment tag
		- [ ] Allow defining style tags
- [ ] Additional features
	- [ ] Automatically use white text color if selection area is black
	- [ ] Auto-clean - selected area on a selected layer is automatically filled with background color

### Generate GIMP library type stubs

Using the stub generator from https://github.com/pygobject/pygobject-stubs

```sh
python -m pygobject_stub_generator Babl 0.1 -u ~/Nextcloud/Projekte/gimp-typertools/.venv/lib/python3.*/site-packages/gi-stubs/repository/Babl.pyi
python -m pygobject_stub_generator Gegl 0.4 -u ~/Nextcloud/Projekte/gimp-typertools/.venv/lib/python3.*/site-packages/gi-stubs/repository/Gegl.pyi
python -m pygobject_stub_generator Gimp 3.0 -u ~/Nextcloud/Projekte/gimp-typertools/.venv/lib/python3.*/site-packages/gi-stubs/repository/Gimp.pyi
python -m pygobject_stub_generator GimpUi 3.0 -u ~/Nextcloud/Projekte/gimp-typertools/.venv/lib/python3.*/site-packages/gi-stubs/repository/GimpUi.pyi
```

### Relevant GIMP issues

- [!2217: Vertical text alignment](https://gitlab.gnome.org/GNOME/gimp/-/merge_requests/2217) - would allow removal of
  the manual (somewhat inaccurate) text centering logic, currently stalled but planned for GIMP 3.4
- [!2923: Allow querying currently active image](https://gitlab.gnome.org/GNOME/gimp/-/merge_requests/2923) - would
  allow using the plugin on multiple images without having to close and reopen the dialog in-between. Already merged,
  planned for release in GIMP 3.3
- [#9398: Assertion fails with parasite detachment](https://gitlab.gnome.org/GNOME/gimp/-/work_items/9398) - an error
  message appears in terminal output when undoing then redoing a text layer creation, but it works fine
- [#10306: Allow plugins to add docks](https://gitlab.gnome.org/GNOME/gimp/-/work_items/10306) - would be nicer than
  having the dialogs, no progress yet though

---

This tool is proudly created with zero usage of GenAI.