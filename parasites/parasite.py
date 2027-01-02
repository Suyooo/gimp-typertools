from __future__ import annotations

from abc import ABC, abstractmethod

import gi

import constants

gi.require_version("Gimp", constants.GI_VERSION_GIMP)
from gi.repository import Gimp


class AbstractParasite(ABC):
	name: str

	@abstractmethod
	def get_parasite(self) -> Gimp.Parasite: ...

	def save_in(self, obj: None | Gimp.Image | Gimp.Item):
		if obj is None:
			Gimp.attach_parasite(self.get_parasite())
		else:
			obj.attach_parasite(self.get_parasite())

	@classmethod
	@abstractmethod
	def load_from(
		cls, obj: None | Gimp.Image | Gimp.Item
	) -> AbstractParasite | None: ...

	@classmethod
	def load_from_abstract(
		cls, obj: None | Gimp.Image | Gimp.Item
	) -> AbstractParasite | None:
		if obj is None:
			parasite = Gimp.get_parasite(cls.name)
		else:
			parasite = obj.get_parasite(cls.name)
		return cls.load_from_parasite(parasite) if parasite else None

	@classmethod
	@abstractmethod
	def load_from_parasite(cls, parasite: Gimp.Parasite) -> AbstractParasite: ...

	@classmethod
	def delete_from(cls, obj: None | Gimp.Image | Gimp.Item):
		if obj is None:
			Gimp.detach_parasite(cls.name)
		else:
			obj.detach_parasite(cls.name)


class ParasiteVersionException(Exception):
	"""Exception raised on parasite version mismatch."""

	def __init__(self, actual_version: int, expected_version: int):
		super().__init__(
			f"Parasite is version {actual_version}, expected {expected_version}"
		)
