from __future__ import annotations

import struct

import gi

import constants
from parasites.parasite import AbstractParasite, ParasiteVersionException
from utils import bytes_to_signed_int_list, signed_int_list_to_bytes

gi.require_version("Gimp", constants.GI_VERSION_GIMP)
from gi.repository import Gimp

STRUCT_FORMAT = "Biiii"  # version, left x, top y, right x, bottom y


class ParasiteLayerInfoV1(AbstractParasite):
	name = "typertools/layerinfo"

	def __init__(self, x1: int, y1: int, x2: int, y2: int):
		self.x1 = x1
		self.y1 = y1
		self.x2 = x2
		self.y2 = y2

	def get_parasite(self):
		return Gimp.Parasite.new(
			self.name,
			Gimp.PARASITE_PERSISTENT | Gimp.PARASITE_UNDOABLE,
			bytes_to_signed_int_list(
				struct.pack(
					STRUCT_FORMAT,
					1,
					self.x1,
					self.y1,
					self.x2,
					self.y2,
				)
			),
		)

	@classmethod
	def load_from(cls, obj) -> ParasiteLayerInfoV1 | None:
		res = super().load_from_abstract(obj)
		if not res:
			return None
		assert isinstance(res, cls)
		return res

	@classmethod
	def load_from_parasite(cls, parasite: Gimp.Parasite) -> ParasiteLayerInfoV1:
		data = signed_int_list_to_bytes(parasite.get_data())

		[version] = struct.unpack_from("B", data)
		if version != 1:
			raise ParasiteVersionException(version, 1)

		[_, x1, y1, x2, y2] = struct.unpack(
			STRUCT_FORMAT,
			data,
		)
		return ParasiteLayerInfoV1(x1, y1, x2, y2)
