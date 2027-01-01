import os

import gi

import constants

gi.require_version("Gimp", constants.GI_VERSION_GIMP)
from gi.repository import Gimp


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


def res_path(path: str) -> str:
	return os.path.join(os.path.dirname(__file__), path)


def bytes_to_signed_int_list(bytes: bytes):
	return [b - 256 if b >= 128 else b for b in bytes]


def signed_int_list_to_bytes(ints: list[int]):
	return bytes([b + 256 if b < 0 else b for b in ints])
