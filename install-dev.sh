#!/bin/sh
mkdir -p "$HOME/.config/GIMP/3.2/plug-ins"
ln -s "$(realpath $(dirname $0))" "$HOME/.config/GIMP/3.2/plug-ins/gimp-typertools"