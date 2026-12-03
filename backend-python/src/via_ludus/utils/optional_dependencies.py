from functools import wraps
from importlib import import_module
from importlib.util import find_spec


class OptionalDependencyError(ImportError):
	"""Optional dependency unavailable."""


def is_module_available(module_name):
	"""Return whether module_name can be imported, without importing it.

	Only the module's location is looked up, so checking a large
	library (SciPy, say) costs nothing at import time.
	"""
	try:
		return find_spec(module_name) is not None
	except ModuleNotFoundError:
		# A parent package is missing, as for "scipy.sparse" without
		# SciPy.
		return False


def requires_extra(module_name, extra_name):
	def decorator(func):
		@wraps(func)
		def wrapper(*args, **kwargs):
			try:
				import_module(module_name)
			except ModuleNotFoundError as exc:
				# Only handle the requested dependency being missing,
				# not a missing dependency inside that module.
				if exc.name != module_name and not (
					exc.name and module_name.startswith(exc.name + ".")
				):
					raise

				raise OptionalDependencyError(
					f"{func.__module__}.{func.__qualname__}() requires "
					f"{module_name!r}. From the via-ludus project root, run "
					f'`pip install -e ".[{extra_name}]"`.'
				) from exc

			return func(*args, **kwargs)

		return wrapper

	return decorator

