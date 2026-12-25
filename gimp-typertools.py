#!/usr/bin/env python3
#
#   This program is free software: you can redistribute it and/or modify
#   it under the terms of the GNU General Public License as published by
#   the Free Software Foundation; either version 3 of the License, or
#   (at your option) any later version.
#
#   This program is distributed in the hope that it will be useful,
#   but WITHOUT ANY WARRANTY; without even the implied warranty of
#   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#   GNU General Public License for more details.
#
#   You should have received a copy of the GNU General Public License
#   along with this program.  If not, see <https://www.gnu.org/licenses/>.

import sys
from collections.abc import Sequence
from typing import Any

import gi

gi.require_version("Gimp", "3.0")
from gi.repository import Gimp

gi.require_version("Gegl", "0.4")
from gi.repository import Gegl, GLib

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

"""
A Python plugin.
Tests GimpProcedureDialog.

Temporarily, just testing widgets for subclasses of GimpResource.
Temporarily, just testing Brush subclass of Resource.
FUTURE: For all the parameter types.
Formerly PF_ constants, now all parameters for which GimpParamSpecs exist.

Not localized, no i18n
"""


def test_dialog(
	procedure: Gimp.Procedure,
	run_mode: Gimp._RunModeValueType,
	image: Gimp.Image,
	drawables: Sequence[Gimp.Drawable],
	config: Gimp.ProcedureConfig,
	*data: Any,
):
	"""
	Just a standard shell for a plugin.
	"""
	if run_mode == Gimp.RunMode.INTERACTIVE:
		gi.require_version("GimpUi", "3.0")
		from gi.repository import GimpUi

		GimpUi.init("python-fu-test-dialog")
		Gegl.init(None)
		dialog = GimpUi.ProcedureDialog(procedure=procedure, config=config)
		dialog.fill(None)
		if not dialog.run():
			dialog.destroy()
			return procedure.new_return_values(Gimp.PDBStatusType.CANCEL, GLib.Error())
		else:
			dialog.destroy()

	[_, has_selection, x1, y1, x2, y2] = image.get_selection().bounds(image)

	if not has_selection:
		errorDialog = Gtk.MessageDialog(
			message_type=Gtk.MessageType.ERROR,
			text="No selection. Select the speech bubble area first.",
			buttons=Gtk.ButtonsType.CLOSE,
		)
		errorDialog.run()
		return procedure.new_return_values(Gimp.PDBStatusType.CANCEL, GLib.Error())

	Gimp.context_push()

	font = Gimp.fonts_get_list()[0]
	text_layer = Gimp.TextLayer.new(image, "Hello World", font, 32, Gimp.Unit.pixel())
	image.insert_layer(text_layer, None, 0)

	text_layer.set_justification(Gimp.TextJustification.CENTER)
	text_layer.set_offsets(x1, y1)
	text_layer.resize(x2 - x1, y2 - y1)

	Gimp.displays_flush()

	Gimp.context_pop()

	return procedure.new_return_values(Gimp.PDBStatusType.SUCCESS, GLib.Error())


class TestDialogPlugin(Gimp.PlugIn):
	def do_set_i18n(self, procname):
		return False

	def do_query_procedures(self):
		return ["python-fu-test-dialog"]

	def do_create_procedure(self, name):
		procedure = Gimp.ImageProcedure.new(
			self, name, Gimp.PDBProcType.PLUGIN, test_dialog, None
		)
		procedure.set_sensitivity_mask(
			Gimp.ProcedureSensitivityMask.NO_DRAWABLES
			| Gimp.ProcedureSensitivityMask.DRAWABLE
			| Gimp.ProcedureSensitivityMask.DRAWABLES
		)
		procedure.set_documentation("TyperTools", "TyperTools", name)
		procedure.set_menu_label("TyperTools...")
		procedure.add_menu_path("<Image>/Tools")
		procedure.set_attribution("Suyooo", "Suyooo", "2026")

		return procedure


from typing import Any

plug_in_type: Any = TestDialogPlugin.__gtype__
Gimp.main(plug_in_type, sys.argv)
