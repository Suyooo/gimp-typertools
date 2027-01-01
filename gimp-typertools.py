#!/usr/bin/env python3
# noqa: N999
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

import gi
from gi.repository import GObject

import constants
from procedures.check_parasite import check_parasite
from procedures.insert_text import insert_text
from procedures.open_dialog import open_dialog

gi.require_version("Gimp", constants.GI_VERSION_GIMP)
from gi.repository import Gimp


class TyperToolsPlugin(Gimp.PlugIn):
	def do_set_i18n(self, procname):
		return False

	def do_query_procedures(self):
		return [
			constants.PROCEDURE_CHECK_PARASITE,
			constants.PROCEDURE_INSERT_TEXT,
			constants.PROCEDURE_OPEN_DIALOG,
		]

	def do_create_procedure(self, name):
		if name == constants.PROCEDURE_CHECK_PARASITE:
			procedure = Gimp.ImageProcedure.new(
				self, name, Gimp.PDBProcType.PLUGIN, check_parasite, None
			)
			procedure.set_documentation("TyperTools Check Parasite", None, name)
			procedure.set_menu_label("TyperTools Check Parasite")
		elif name == constants.PROCEDURE_INSERT_TEXT:
			procedure = Gimp.ImageProcedure.new(
				self, name, Gimp.PDBProcType.PLUGIN, insert_text, None
			)
			procedure.set_documentation("TyperTools Insert Text", None, name)
			procedure.set_menu_label("TyperTools Insert Text")

			procedure.add_string_argument(
				"text", "_Text", "Text", "", GObject.ParamFlags.READWRITE
			)
			procedure.add_font_argument(
				"font",
				"_Font",
				"Font",
				False,
				Gimp.Font.get_by_name("Sans-serif"),
				False,
				GObject.ParamFlags.READWRITE,
			)
			procedure.add_int_argument(
				"size", "_Size", "Size", 1, 512, 32, GObject.ParamFlags.READWRITE
			)
		elif name == constants.PROCEDURE_OPEN_DIALOG:
			procedure = Gimp.ImageProcedure.new(
				self, name, Gimp.PDBProcType.PLUGIN, open_dialog, None
			)
			procedure.set_documentation("TyperTools Open Dialog", None, name)
			procedure.set_sensitivity_mask(
				Gimp.ProcedureSensitivityMask.NO_DRAWABLES
				| Gimp.ProcedureSensitivityMask.DRAWABLE
				| Gimp.ProcedureSensitivityMask.DRAWABLES
			)
			procedure.set_menu_label("TyperTools...")
			procedure.add_menu_path("<Image>/Tools")
		else:
			raise ValueError(f"Unhandled procedure {name}")

		procedure.set_attribution("Suyooo", "Suyooo", "2026")
		return procedure


from typing import Any

plug_in_type: Any = TyperToolsPlugin.__gtype__
Gimp.main(plug_in_type, sys.argv)
