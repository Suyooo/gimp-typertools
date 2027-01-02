from __future__ import annotations

import gi

import constants
from parasites.parasite import AbstractParasite, ParasiteVersionException

gi.require_version("Gimp", constants.GI_VERSION_GIMP)
from gi.repository import Gimp


class ParasiteInputTextV1(AbstractParasite):
	name = "typertools/inputtext"

	def __init__(self, text: str):
		self.text = text

	def get_parasite(self):
		return Gimp.Parasite.new(
			self.name,
			0,
			("1" + self.text).encode("utf-8"),
		)

	@classmethod
	def load_from(cls, obj) -> ParasiteInputTextV1 | None:
		res = super().load_from_abstract(obj)
		if not res:
			return None
		assert isinstance(res, cls)
		return res

	@classmethod
	def load_from_parasite(cls, parasite: Gimp.Parasite) -> ParasiteInputTextV1:
		text = bytes(parasite.get_data()).decode("utf-8")
		if text[0] != "1":
			raise ParasiteVersionException(int(text[0]), 1)

		return ParasiteInputTextV1(text[1:])
