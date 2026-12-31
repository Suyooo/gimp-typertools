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

import struct
import sys
from collections.abc import Sequence
from typing import Any

import cairo
import gi
from gi.repository import GLib, GObject

gi.require_version("Gimp", "3.0")
from gi.repository import Gimp

gi.require_version("GimpUi", "3.0")
from gi.repository import GimpUi

gi.require_version("Gegl", "0.4")
from gi.repository import Gegl

gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, Gtk, Pango

COLOR_BLACK: Gegl.Color | None = None
COLOR_WHITE: Gegl.Color | None = None

PARASITE_GLOBAL_TEXT = "typertools/inputtext"
PARASITE_LAYERINFO_NAME = "typertools/layerinfo"
PARASITE_LAYERINFO_STRUCT_FORMAT = "Biiii"  # version, left x, top y, right x, bottom y

PROCEDURE_OPEN_DIALOG = "typertools-open-dialog"
PROCEDURE_CREATE_TEXT = "typertools-create-text"
PROCEDURE_CHECK_PARASITE = "typertools-check-parasite"


def bytes_to_signed_int_list(bytes: bytes):
	return [b - 256 if b >= 128 else b for b in bytes]


def signed_int_list_to_bytes(ints: list[int]):
	return bytes([b + 256 if b < 0 else b for b in ints])


def run_procedure(
	procedure_name: str, image: Gimp.Image, **kwargs
) -> Gimp.PDBStatusType | None:
	pdb = Gimp.get_pdb()
	assert pdb
	proc = pdb.lookup_procedure(procedure_name)
	if not proc:
		raise NameError(f"Unknown procedure {procedure_name}")

	config = proc.create_config()
	config.set_property("run_mode", Gimp.RunMode.NONINTERACTIVE)
	config.set_property("image", image)
	for key, val in kwargs.items():
		config.set_property(key, val)

	result = proc.run(config)
	if result.length() > 0:
		first = result.index(0)
		if isinstance(first, Gimp.PDBStatusType):
			return first
	return None


def on_overlay_realize(draw_area: Gtk.DrawingArea):
	window = draw_area.get_window()
	if window:
		window.set_pass_through(True)


def on_overlay_draw(
	draw_area: Gtk.DrawingArea, ctx: cairo.Context, text_view: Gtk.TextView
):
	iter = text_view.get_buffer().get_iter_at_line(0)
	cur_pos = text_view.get_buffer().get_property("cursor-position")
	cur_line = text_view.get_buffer().get_iter_at_offset(cur_pos)
	cur_line.backward_chars(cur_line.get_line_offset())

	yoff = 0
	font_metrics = text_view.get_pango_context().get_metrics()
	font_desc = text_view.get_pango_context().get_font_description()
	assert font_metrics and font_desc
	# yoff = average of descender height and distance between line top and logical text top
	# See https://docs.gtk.org/Pango/struct.FontMetrics.html for a neat diagram
	yoff = (1 - (font_metrics.get_ascent() / font_metrics.get_height())) / 2 * (
		font_desc.get_size() / Pango.SCALE
	) + 1

	ctx.set_line_width(0.5)

	while not iter.is_end():
		[y, h] = text_view.get_line_yrange(iter)
		line_y = y + yoff + 0.5

		if iter.equal(cur_line):
			ctx.set_source_rgba(0, 0, 1, 0.1)
			ctx.rectangle(0, line_y, draw_area.get_allocated_width(), h)
			ctx.fill()

		if not iter.is_start():
			ctx.set_source_rgba(0, 0, 0, 1)
			ctx.move_to(0, line_y)
			ctx.line_to(draw_area.get_allocated_width(), line_y)
			ctx.stroke()

		iter.forward_line()


def on_text_view_draw(
	text_view: Gtk.TextView, ctx: cairo.Context, draw_area: Gtk.DrawingArea
):
	draw_area.queue_draw()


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

	gtk_settings = Gtk.Settings.get_default()
	use_header_bar = (
		gtk_settings.get_property("gtk-dialogs-use-header") if gtk_settings else True
	)
	dialog = GimpUi.Dialog(use_header_bar=use_header_bar, title="TyperTools")
	GimpUi.window_set_transient(dialog)
	dialog.add_button("Close", Gtk.ResponseType.CLOSE)
	dialog.set_default_size(400, 500)

	css = Gtk.CssProvider.new()
	css.load_from_data("""
		#text_input {
			background-color: #fafafa;
		}
		#text_input textview, #text_input text {
			background: none;
		}
	""")
	screen = Gdk.Screen.get_default()
	assert screen
	dialog.get_style_context().add_provider_for_screen(
		screen, css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
	)

	text_input_buffer = Gtk.TextBuffer.new()
	text_parasite = Gimp.get_parasite(PARASITE_GLOBAL_TEXT)
	if text_parasite:
		text_input_buffer.set_text(bytes(text_parasite.get_data()).decode("utf-8"))
	text_input_buffer.connect(
		"changed",
		lambda _: Gimp.attach_parasite(
			Gimp.Parasite.new(
				PARASITE_GLOBAL_TEXT,
				0,
				text_input_buffer.get_text(
					text_input_buffer.get_start_iter(),
					text_input_buffer.get_end_iter(),
					True,
				).encode("utf-8"),
			)
		),
	)

	vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, homogeneous=False, spacing=10)
	dialog.get_content_area().add(vbox)
	vbox.set_margin_start(margin=12)
	vbox.set_margin_end(12)
	vbox.set_margin_top(12)
	vbox.set_visible(True)

	name_label = Gtk.Label(label=f"Inserting into {image.get_name()}")
	name_label.set_visible(True)
	vbox.add(name_label)

	create_button = GimpUi.Button(label="Insert highlighted line as text layer")
	create_button.connect(
		"clicked", lambda _: handle_create_text_click(image, text_input_buffer)
	)
	create_button.set_visible(True)
	vbox.add(create_button)

	check_button = GimpUi.Button(label="Check parasite")
	check_button.connect(
		"clicked", lambda _: run_procedure(PROCEDURE_CHECK_PARASITE, image)
	)
	check_button.set_visible(True)
	vbox.add(check_button)

	text_input_container = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
	text_input_container.set_visible(True)
	text_input_container.set_name("text_input")
	overlay = Gtk.Overlay.new()
	overlay.set_visible(True)
	scrolled_window = Gtk.ScrolledWindow.new()
	scrolled_window.set_vexpand(True)
	scrolled_window.set_visible(True)
	text_view = Gtk.TextView.new_with_buffer(text_input_buffer)
	text_view.set_left_margin(4)
	text_view.set_right_margin(4)
	text_view.set_top_margin(2)
	text_view.set_bottom_margin(2)
	text_view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
	text_view.set_accepts_tab(False)
	text_view.set_visible(True)
	scrolled_window.add(text_view)
	draw_area = Gtk.DrawingArea.new()
	draw_area.set_visible(True)
	overlay.add(draw_area)
	overlay.add_overlay(scrolled_window)
	text_input_container.add(overlay)
	vbox.add(text_input_container)

	draw_area.connect("realize", on_overlay_realize)
	draw_area.connect("draw", on_overlay_draw, text_view)
	text_view.connect("draw", on_text_view_draw, overlay)

	dialog.run()
	dialog.destroy()
	return procedure.new_return_values(Gimp.PDBStatusType.CANCEL, GLib.Error())


def handle_create_text_click(image: Gimp.Image, buffer: Gtk.TextBuffer):
	current_line_idx = buffer.get_iter_at_offset(
		buffer.get_property("cursor-position")
	).get_line()
	start_pos = buffer.get_iter_at_line(current_line_idx)
	end_pos = start_pos.copy()
	end_pos.forward_to_line_end()

	result = run_procedure(
		PROCEDURE_CREATE_TEXT,
		image=image,
		text=start_pos.get_visible_text(end_pos),
		font=Gimp.context_get_font(),
		size=32,
	)

	if result == Gimp.PDBStatusType.SUCCESS:
		end_pos.forward_line()
		buffer.place_cursor(end_pos)


def create_text(
	procedure: Gimp.Procedure,
	run_mode: Gimp._RunModeValueType,
	image: Gimp.Image,
	drawables: Sequence[Gimp.Drawable],
	config: Gimp.ProcedureConfig,
	*data: Any,
):
	[_, has_selection, sel_x1, sel_y1, sel_x2, sel_y2] = image.get_selection().bounds(
		image
	)

	if not has_selection:
		errorDialog = Gtk.MessageDialog(
			message_type=Gtk.MessageType.ERROR,
			text="No selection. Select the speech bubble area first.",
			buttons=Gtk.ButtonsType.CLOSE,
		)
		errorDialog.run()
		return procedure.new_return_values(
			Gimp.PDBStatusType.CALLING_ERROR, GLib.Error()
		)

	text: str = config.get_property("text")
	font: Gimp.Font = config.get_property("font")
	size: int = config.get_property("size")

	if not text:
		errorDialog = Gtk.MessageDialog(
			message_type=Gtk.MessageType.ERROR,
			text="No text in this line.",
			buttons=Gtk.ButtonsType.CLOSE,
		)
		errorDialog.run()
		return procedure.new_return_values(
			Gimp.PDBStatusType.CALLING_ERROR, GLib.Error()
		)

	layers = image.get_selected_layers()

	Gimp.context_push()
	image.undo_group_start()
	try:
		selection_channel = image.get_selection().save(image)

		# Create new text layer with default style
		text_layer = Gimp.TextLayer.new(image, text, font, size, Gimp.Unit.pixel())
		if len(layers) > 0:
			if layers[0].is_group_layer():
				image.insert_layer(text_layer, layers[0], 0)
			else:
				parent = layers[0].get_parent()
				if parent and parent.is_layer():
					parent_layer: Gimp.Layer = parent  # ty: ignore[invalid-assignment]
					image.insert_layer(
						text_layer,
						parent_layer,
						parent_layer.get_children().index(layers[0]),
					)
				elif layers[0] in image.get_layers():
					image.insert_layer(
						text_layer, None, image.get_layers().index(layers[0])
					)
				else:
					image.insert_layer(text_layer, None, 0)
		else:
			image.insert_layer(text_layer, None, 0)

		# Store selection bounding box as parasite
		text_layer.attach_parasite(
			Gimp.Parasite.new(
				PARASITE_LAYERINFO_NAME,
				Gimp.PARASITE_PERSISTENT | Gimp.PARASITE_UNDOABLE,
				bytes_to_signed_int_list(
					struct.pack(
						PARASITE_LAYERINFO_STRUCT_FORMAT,
						1,
						sel_x1,
						sel_y1,
						sel_x2,
						sel_y2,
					)
				),
			)
		)

		# Set initial position and base properties
		assert COLOR_BLACK and COLOR_WHITE
		text_layer.set_color(COLOR_BLACK)
		text_layer.set_justification(Gimp.TextJustification.CENTER)
		text_layer.set_outline(Gimp.TextOutline.STROKE_FILL)
		text_layer.set_outline_width(2, Gimp.Unit.pixel())
		text_layer.set_outline_color(COLOR_WHITE)
		text_layer.set_offsets(sel_x1, sel_y1)
		text_layer.resize(sel_x2 - sel_x1, sel_y2 - sel_y1)

		# Center vertically by selecting the text by alpha and using the bounds of that selection to estimate text height
		image.select_item(Gimp.ChannelOps.REPLACE, text_layer)
		[_, _, _, text_y1, _, text_y2] = image.get_selection().bounds(image)
		text_height = text_y2 - text_y1
		text_offset_y = text_y1 - sel_y1
		text_layer.set_offsets(
			sel_x1, ((sel_y2 - sel_y1) - text_height) // 2 - text_offset_y + sel_y1
		)

		# Resize text layer to cover selected area
		text_layer.resize(sel_x2 - sel_x1, text_offset_y + text_height)

		# Restore selection
		image.select_item(Gimp.ChannelOps.REPLACE, selection_channel)
		image.remove_channel(selection_channel)
	finally:
		image.undo_group_end()
		Gimp.context_pop()
		Gimp.displays_flush()

	image.set_selected_layers([text_layer])
	return procedure.new_return_values(Gimp.PDBStatusType.SUCCESS, GLib.Error())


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
	parasite = layer.get_parasite(PARASITE_LAYERINFO_NAME)
	if parasite:
		data = struct.unpack(
			PARASITE_LAYERINFO_STRUCT_FORMAT,
			signed_int_list_to_bytes(parasite.get_data()),
		)
		Gimp.message(f"unpacked {data}")
	return procedure.new_return_values(Gimp.PDBStatusType.SUCCESS, GLib.Error())


class TestDialogPlugin(Gimp.PlugIn):
	def __init__(self):
		global COLOR_BLACK, COLOR_WHITE
		COLOR_BLACK = Gimp.color_parse_name("black")
		COLOR_WHITE = Gimp.color_parse_name("white")

	def do_set_i18n(self, procname):
		return False

	def do_query_procedures(self):
		return [PROCEDURE_CHECK_PARASITE, PROCEDURE_CREATE_TEXT, PROCEDURE_OPEN_DIALOG]

	def do_create_procedure(self, name):
		if name == PROCEDURE_CHECK_PARASITE:
			procedure = Gimp.ImageProcedure.new(
				self, name, Gimp.PDBProcType.PLUGIN, check_parasite, None
			)
			procedure.set_documentation("TyperTools Check Parasite", None, name)
			procedure.set_menu_label("TyperTools Check Parasite")
		elif name == PROCEDURE_CREATE_TEXT:
			procedure = Gimp.ImageProcedure.new(
				self, name, Gimp.PDBProcType.PLUGIN, create_text, None
			)
			procedure.set_documentation("TyperTools Create Text", None, name)
			procedure.set_menu_label("TyperTools Create Text")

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
		elif name == PROCEDURE_OPEN_DIALOG:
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

plug_in_type: Any = TestDialogPlugin.__gtype__
Gimp.main(plug_in_type, sys.argv)
