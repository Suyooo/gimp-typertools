import cairo
import gi

import constants
from parasites.inputtext import ParasiteInputTextV1
from procedures.check_parasite import PROCNAME_CHECK_PARASITE
from procedures.insert_text import PROCNAME_INSERT_TEXT
from ui.dialog import Dialog
from utils import run_procedure

gi.require_version("Gimp", constants.GI_VERSION_GIMP)
from gi.repository import Gimp

gi.require_version("Gtk", constants.GI_VERSION_GTK)
from gi.repository import Gtk, Pango


class MainDialog(Dialog):
	def __init__(self, image: Gimp.Image):
		super().__init__("ui/main.ui", css=True)

		name_label = self.get_object("label_filename", Gtk.Label)
		name_label.set_label(f"Inserting into {image.get_name()}")

		self.image = image
		self.drawingarea_input = self.get_object("drawingarea_input", Gtk.DrawingArea)
		self.textview_input = self.get_object("textview_input", Gtk.TextView)
		self.textbuffer_input = self.textview_input.get_buffer()

		existing_input = ParasiteInputTextV1.load_from(None)
		if existing_input:
			self.textbuffer_input.set_text(existing_input.text)
		self.textbuffer_input.connect(
			"changed",
			lambda _: ParasiteInputTextV1(
				self.textbuffer_input.get_text(
					self.textbuffer_input.get_start_iter(),
					self.textbuffer_input.get_end_iter(),
					True,
				)
			).save_in(None),
		)

		self.builder.connect_signals(
			{
				"on_button_insert_clicked": self.on_button_insert_clicked,
				"on_button_parasite_clicked": lambda _: run_procedure(
					PROCNAME_CHECK_PARASITE, image
				),
				"on_drawingarea_input_draw": self.on_drawingarea_input_draw,
				"on_textview_input_draw": lambda _, __: (
					self.drawingarea_input.queue_draw()
				),
			}
		)

	def on_button_insert_clicked(self, button: Gtk.Button):
		current_line_idx = self.textbuffer_input.get_iter_at_offset(
			self.textbuffer_input.get_property("cursor-position")
		).get_line()
		start_pos = self.textbuffer_input.get_iter_at_line(current_line_idx)
		end_pos = start_pos.copy()
		end_pos.forward_to_line_end()

		result = run_procedure(
			PROCNAME_INSERT_TEXT,
			image=self.image,
			text=start_pos.get_visible_text(end_pos),
			font=Gimp.context_get_font(),
			size=32,
		)

		if result == Gimp.PDBStatusType.SUCCESS:
			end_pos.forward_line()
			self.textbuffer_input.place_cursor(end_pos)

	def on_drawingarea_input_draw(
		self, drawingarea_input: Gtk.DrawingArea, ctx: cairo.Context
	):
		iter = self.textview_input.get_buffer().get_iter_at_line(0)
		cur_pos = self.textview_input.get_buffer().get_property("cursor-position")
		cur_line = self.textview_input.get_buffer().get_iter_at_offset(cur_pos)
		cur_line.backward_chars(cur_line.get_line_offset())

		font_metrics = self.textview_input.get_pango_context().get_metrics()
		font_desc = self.textview_input.get_pango_context().get_font_description()
		assert font_metrics and font_desc

		# yoff = average of descender height and distance between line top and logical text top
		# See https://docs.gtk.org/Pango/struct.FontMetrics.html for a neat diagram
		yoff = (1 - (font_metrics.get_ascent() / font_metrics.get_height())) / 2 * (
			font_desc.get_size() / Pango.SCALE
		) + 1

		ctx.set_line_width(0.5)

		while not iter.is_end():
			[y, h] = self.textview_input.get_line_yrange(iter)
			line_y = y + yoff + 0.5

			if iter.equal(cur_line):
				ctx.set_source_rgba(0, 0, 1, 0.1)
				ctx.rectangle(0, line_y, drawingarea_input.get_allocated_width(), h)
				ctx.fill()

			if not iter.is_start():
				ctx.set_source_rgba(0, 0, 0, 1)
				ctx.move_to(0, line_y)
				ctx.line_to(drawingarea_input.get_allocated_width(), line_y)
				ctx.stroke()

			iter.forward_line()
