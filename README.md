An alternative to the TyperTools plugin for GIMP 3. Example script here is currently from the GIMP examples https://gitlab.gnome.org/GNOME/gimp/-/blob/master/plug-ins/python/test-dialog.py

# Generate GIMP library type stubs

Using the stub generator from https://github.com/pygobject/pygobject-stubs

```sh
python -m pygobject_stub_generator Babl 0.1 -u ~/Nextcloud/Projekte/gimp-typertools/.venv/lib/python3.*/site-packages/gi-stubs/repository/Babl.pyi
python -m pygobject_stub_generator Gegl 0.4 -u ~/Nextcloud/Projekte/gimp-typertools/.venv/lib/python3.*/site-packages/gi-stubs/repository/Gegl.pyi
python -m pygobject_stub_generator Gimp 3.0 -u ~/Nextcloud/Projekte/gimp-typertools/.venv/lib/python3.*/site-packages/gi-stubs/repository/Gimp.pyi
python -m pygobject_stub_generator GimpUi 3.0 -u ~/Nextcloud/Projekte/gimp-typertools/.venv/lib/python3.*/site-packages/gi-stubs/repository/GimpUi.pyi
```

# TODO

- [ ] Feature parity with original TyperTools
	- [ ] Text layer creation
		- [x] Create text box at selection area
		- [x] Set text color to black
		- [x] Vertically center (parasite)
		- [ ] Add text layer in selected group/above selected layer
	- [ ] Dialog
		- [ ] Buttons to create text layer without closing
		- [ ] Textarea to enter desired text
		- [ ] Can select line to insert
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
- [ ] New features
	- [ ] Automatically use white text color if selection area is black
	- [ ] Auto-clean - selected area on a selected layer is automatically filled with background color