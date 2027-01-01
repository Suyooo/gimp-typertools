from typing import TypeVar

import gi

gi.require_version("GimpUi", "3.0")
from gi.repository import GimpUi

gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, Gtk

from utils import res_path


class Dialog:
	builder: Gtk.Builder
	dialog: GimpUi.Dialog

	def __init__(self, path: str, css: bool = False):
		# Build dialog from definition file
		self.builder = Gtk.Builder.new_from_file(res_path(path))
		self.dialog = self.get_object("root", GimpUi.Dialog)

		if css:
			# Add CSS styling
			css_provider = Gtk.CssProvider.new()
			css_provider.load_from_path(res_path(path.replace(".ui", ".css")))
			screen = Gdk.Screen.get_default()
			assert screen
			self.dialog.get_style_context().add_provider_for_screen(
				screen, css_provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
			)

	def run(self):
		self.dialog.run()
		self.dialog.destroy()

	T = TypeVar("T")

	def get_object(self, name: str, type: type[T]) -> T:
		obj = self.builder.get_object(name)
		assert isinstance(obj, type)
		return obj
