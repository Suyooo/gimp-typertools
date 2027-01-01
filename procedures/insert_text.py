import struct
from collections.abc import Sequence
from typing import Any

import gi
from gi.repository import GLib

import constants
from utils import bytes_to_signed_int_list

gi.require_version("Gimp", constants.GI_VERSION_GIMP)
from gi.repository import Gimp

gi.require_version("Gtk", constants.GI_VERSION_GTK)
from gi.repository import Gtk


def insert_text(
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
			text="There is no area selected in the image. Select the speech bubble area first.",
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
			text="There is no text in the selected line.",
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
				constants.PARASITE_LAYERINFO_NAME,
				Gimp.PARASITE_PERSISTENT | Gimp.PARASITE_UNDOABLE,
				bytes_to_signed_int_list(
					struct.pack(
						constants.PARASITE_LAYERINFO_STRUCT_FORMAT,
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
		text_layer.set_color(Gimp.color_parse_name("black"))
		text_layer.set_justification(Gimp.TextJustification.CENTER)
		text_layer.set_outline(Gimp.TextOutline.STROKE_FILL)
		text_layer.set_outline_width(2, Gimp.Unit.pixel())
		text_layer.set_outline_color(Gimp.color_parse_name("white"))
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
