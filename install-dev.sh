#!/bin/sh
mkdir -p "$HOME/.config/GIMP/3.2/plug-ins/gimp-typertools"
ln -s "$(realpath gimp-typertools.py)" "$HOME/.config/GIMP/3.2/plug-ins/gimp-typertools/gimp-typertools.py"