import textwrap

import pytest

pytest.importorskip("networkx")

from via_ludus.ai import AgentBase
from via_ludus.ai.via_ludus_agents import graph_agents
from via_ludus.ai.via_ludus_agents.graph_agents import GRAPH_AGENTS, GraphAgent


# Positions the agents are asked to move in: the opening and a few
# reproducible random midgames, on two sizes. The opening matters most:
# its graphs are connected, so every centrality is actually computed
# (some agents return early on a disconnected graph).
POSITIONS_CODE = """
	import random

	from via_ludus import PlayerColor, SearchBoard


	def positions():
		for size in (5, 7):
			for seed in range(3):
				rng = random.Random(seed)
				board = SearchBoard(size=size)
				turn = PlayerColor.RED

				for _ in range(0 if seed == 0 else rng.randint(1, 4)):
					move = rng.choice(sorted(board.available))
					board.set(*move, turn.cell)

					if board.winner is not None:
						board.reset(*move)
						break

					turn = turn.opponent

				yield board, turn
"""


def with_positions(code):
	"""Code that can call positions(), for run_without."""
	return textwrap.dedent(POSITIONS_CODE) + "\n" + textwrap.dedent(code)


def every_graph_agent():
	"""Every concrete graph agent by name, registered or not."""
	agents = {
		**AgentBase.get_agents(),
		**AgentBase.get_unavailable_agents(),
	}

	return {
		name: agent_class
		for name, agent_class in agents.items()
		if issubclass(agent_class, GraphAgent)
	}


# ---------------------------------------------------------------------
# Which agents need SciPy
# ---------------------------------------------------------------------

class TestSciPyRequirements:
	def test_the_agents_that_need_scipy_say_so(self, scipy_graph_agents):
		declared = {
			name
			for name, agent_class in every_graph_agent().items()
			if "scipy" in agent_class.required_modules
		}

		assert declared == scipy_graph_agents

	def test_every_graph_agent_names_the_graph_agents_extra(self):
		for agent_class in every_graph_agent().values():
			assert agent_class.required_extra == "graph-agents"

	def test_no_graph_agent_needs_anything_but_scipy(self):
		for agent_class in every_graph_agent().values():
			assert set(agent_class.required_modules) <= {"scipy"}

	def test_with_scipy_every_graph_agent_is_registered(self):
		pytest.importorskip("scipy")

		assert set(GRAPH_AGENTS) == set(every_graph_agent())
		assert not any(
			issubclass(agent_class, GraphAgent)
			for agent_class in AgentBase.get_unavailable_agents().values()
		)

	def test_the_registries_hold_only_available_agents(self):
		for agent_class in GRAPH_AGENTS.values():
			assert agent_class.is_available()


class TestWithoutSciPy:
	def test_every_registered_graph_agent_works(self, run_without, scipy_graph_agents):
		result = run_without(["scipy"], with_positions("""
			import sys

			from via_ludus.ai.via_ludus_agents.graph_agents import GRAPH_AGENTS

			failures = {}

			for name, agent_class in sorted(GRAPH_AGENTS.items()):
				for board, turn in positions():
					try:
						move = agent_class(turn).select_move(board, turn)
						assert move in board.available, move
					except Exception as exc:
						failures[name] = f"{type(exc).__name__}: {exc}"
						break

			result["agents"] = sorted(GRAPH_AGENTS)
			result["failures"] = failures
			result["scipy_loaded"] = any(
				module == "scipy" or module.startswith("scipy.")
				for module in sys.modules
			)
		"""))

		assert result["failures"] == {}
		assert result["agents"]
		assert not set(result["agents"]) & scipy_graph_agents
		assert not result["scipy_loaded"]

	def test_every_agent_that_says_it_needs_scipy_really_does(self, run_without):
		# Pretend each unavailable agent needs nothing and let it play:
		# it must fail by trying to import SciPy. This catches an agent
		# marked as needing SciPy that would in fact work without it.
		result = run_without(["scipy"], with_positions("""
			from via_ludus.ai import AgentBase
			from via_ludus.ai.via_ludus_agents.graph_agents import GraphAgent

			missing_imports = {}

			for name, agent_class in sorted(AgentBase.get_unavailable_agents().items()):
				if not issubclass(agent_class, GraphAgent):
					continue

				agent_class.required_modules = ()
				board, turn = next(positions())

				try:
					agent_class(turn).select_move(board, turn)
				except ModuleNotFoundError as exc:
					missing_imports[name] = exc.name
				else:
					missing_imports[name] = None

			result["missing_imports"] = missing_imports
		"""))

		missing = result["missing_imports"]

		assert missing
		for name, module in missing.items():
			assert module is not None, f"{name} played without SciPy"
			assert module == "scipy" or module.startswith("scipy."), (name, module)

	def test_the_graph_agents_package_still_imports(self, run_without):
		result = run_without(["scipy"], """
			from via_ludus.ai.via_ludus_agents import graph_agents

			result["registries"] = {
				name: len(getattr(graph_agents, name))
				for name in (
					"DISTANCE_AGENTS",
					"PATH_AGENTS",
					"VERTEX_CUT_AGENTS",
					"VERTEX_CENTRALITY_AGENTS",
					"EDGE_CENTRALITY_AGENTS",
				)
			}
		""")

		assert all(size > 0 for size in result["registries"].values())


# ---------------------------------------------------------------------
# Package checks
# ---------------------------------------------------------------------

class TestRegistries:
	def test_graph_agents_is_the_union_of_the_registries(self):
		combined = {
			**graph_agents.DISTANCE_AGENTS,
			**graph_agents.PATH_AGENTS,
			**graph_agents.VERTEX_CUT_AGENTS,
			**graph_agents.VERTEX_CENTRALITY_AGENTS,
			**graph_agents.EDGE_CENTRALITY_AGENTS,
		}

		assert GRAPH_AGENTS == combined

	def test_registered_graph_agents_are_in_the_agent_registry(self):
		registered = AgentBase.get_agents()

		for name, agent_class in GRAPH_AGENTS.items():
			assert registered[name] is agent_class
