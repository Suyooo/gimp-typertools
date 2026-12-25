An alternative to the TyperTools plugin for GIMP 3. Example script here is currently from the GIMP examples https://gitlab.gnome.org/GNOME/gimp/-/blob/master/plug-ins/python/test-dialog.py

# Generate GIMP library type stubs

Using the stub generator from https://github.com/pygobject/pygobject-stubs

```sh
python -m pygobject_stub_generator Babl 0.1 -u ~/Nextcloud/Projekte/gimp-typertools/.venv/lib/python3.*/site-packages/gi-stubs/repository/Babl.pyi
python -m pygobject_stub_generator Gegl 0.4 -u ~/Nextcloud/Projekte/gimp-typertools/.venv/lib/python3.*/site-packages/gi-stubs/repository/Gegl.pyi
python -m pygobject_stub_generator Gimp 3.0 -u ~/Nextcloud/Projekte/gimp-typertools/.venv/lib/python3.*/site-packages/gi-stubs/repository/Gimp.pyi
python -m pygobject_stub_generator GimpUi 3.0 -u ~/Nextcloud/Projekte/gimp-typertools/.venv/lib/python3.*/site-packages/gi-stubs/repository/GimpUi.pyi
```