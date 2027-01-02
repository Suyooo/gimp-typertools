from collections.abc import Sequence
from typing import Any

import gi
from gi.repository import GLib

import constants
from ui.main import MainDialog

gi.require_version("Gimp", constants.GI_VERSION_GIMP)
from gi.repository import Gimp

gi.require_version("GimpUi", constants.GI_VERSION_GIMP)
from gi.repository import GimpUi

gi.require_version("Gegl", constants.GI_VERSION_GEGL)
from gi.repository import Gegl

PROCNAME_OPEN_DIALOG = "typertools-open-dialog"


def open_dialog(
	procedure: Gimp.Procedure,
	run_mode: Gimp._RunModeValueType,
	image: Gimp.Image,
	drawables: Sequence[Gimp.Drawable],
	config: Gimp.ProcedureConfig,
	*data: Any,
):
	GimpUi.init("TyperTools")
	Gegl.init(None)

	dialog = MainDialog(image)
	dialog.run()
	return procedure.new_return_values(Gimp.PDBStatusType.CANCEL, GLib.Error())
