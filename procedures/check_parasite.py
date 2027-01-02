from collections.abc import Sequence
from typing import Any

import gi
from gi.repository import GLib

import constants
from parasites.layerinfo import ParasiteLayerInfoV1

gi.require_version("Gimp", constants.GI_VERSION_GIMP)
from gi.repository import Gimp

PROCNAME_CHECK_PARASITE = "typertools-check-parasite"


def check_parasite(
	procedure: Gimp.Procedure,
	run_mode: Gimp._RunModeValueType,
	image: Gimp.Image,
	drawables: Sequence[Gimp.Drawable],
	config: Gimp.ProcedureConfig,
	*data: Any,
):
	image = Gimp.get_images()[0]
	layer = image.get_selected_layers()[0]
	parasite = ParasiteLayerInfoV1.load_from(layer)
	if parasite:
		Gimp.message(
			f"Original selection: {parasite.x1},{parasite.y1} {parasite.x2},{parasite.y2}"
		)
	return procedure.new_return_values(Gimp.PDBStatusType.SUCCESS, GLib.Error())
