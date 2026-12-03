from abc import ABC, abstractmethod
import inspect
import warnings

from ..player import Player, ScoringPlayer
from ..utils.optional_dependencies import (
	OptionalDependencyError,
	is_module_available,
)


class AgentBase(ABC):
	_registry = {}
	_unavailable = {}
	_warned_agent_names = set()

	# Modules the agent needs beyond via_ludus's own dependencies, such
	# as "scipy". An agent whose modules are not installed is defined but
	# not registered, so it is never listed or offered, and creating one
	# raises an OptionalDependencyError. Subclasses inherit the setting.
	required_modules = ()

	# The extra that installs required_modules, for error messages.
	required_extra = None

	def __init_subclass__(cls, **kwargs):
		super().__init_subclass__(**kwargs)

		if inspect.isabstract(cls):
			return

		name = cls.get_agent_name()

		if name in AgentBase._registry or name in AgentBase._unavailable:
			raise ValueError(f"Duplicate agent name: {name}")

		if cls.missing_modules():
			AgentBase._unavailable[name] = cls
			return

		AgentBase._registry[name] = cls

	def __init__(self, *args, **kwargs):
		missing = type(self).missing_modules()

		if missing:
			install = (
				f' Install it with `pip install -e ".[{self.required_extra}]"` '
				"from the repository root."
				if self.required_extra
				else ""
			)

			raise OptionalDependencyError(
				f"{type(self).__name__} requires {', '.join(missing)}, "
				f"which is not installed.{install}"
			)

		super().__init__(*args, **kwargs)

	@classmethod
	def missing_modules(cls):
		"""The required modules that are not installed."""
		return tuple(
			module_name
			for module_name in cls.required_modules
			if not is_module_available(module_name)
		)

	@classmethod
	def is_available(cls):
		"""Whether every module the agent needs is installed."""
		return not cls.missing_modules()

	@classmethod
	def get_agent_name(cls):
		name = cls.__dict__.get("name")

		if name is not None:
			return name

		name = cls.__name__

		if name not in AgentBase._warned_agent_names:
			warnings.warn(
				f"{name} does not define a custom agent name; "
				"using its class name instead.",
				UserWarning,
				stacklevel=2,
			)
			AgentBase._warned_agent_names.add(name)

		return name

	@classmethod
	def get_agents(cls):
		return dict(AgentBase._registry)

	@classmethod
	def get_unavailable_agents(cls):
		"""Agents that were defined but not registered, by name.

		Each one needs a module that is not installed; see
		required_modules.
		"""
		return dict(AgentBase._unavailable)


class Agent(AgentBase, Player, ABC):
	pass


class ScoringAgent(AgentBase, ScoringPlayer, ABC):
	def score_moves(self, board, color):
		scores = self.evaluate_move_options(board, color)
		available = board.available

		return {
			move: score
			for move, score in scores.items()
			if move in available
		}

	@abstractmethod
	def evaluate_move_options(self, board, color):
		pass

