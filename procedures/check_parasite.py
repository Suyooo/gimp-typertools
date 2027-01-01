import struct
from collections.abc import Sequence
from typing import Any

import gi
from gi.repository import GLib

import constants
from utils import signed_int_list_to_bytes

gi.require_version("Gimp", constants.GI_VERSION_GIMP)
from gi.repository import Gimp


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
	parasite = layer.get_parasite(constants.PARASITE_LAYERINFO_NAME)
	if parasite:
		data = struct.unpack(
			constants.PARASITE_LAYERINFO_STRUCT_FORMAT,
			signed_int_list_to_bytes(parasite.get_data()),
		)
		Gimp.message(f"unpacked {data}")
	return procedure.new_return_values(Gimp.PDBStatusType.SUCCESS, GLib.Error())
