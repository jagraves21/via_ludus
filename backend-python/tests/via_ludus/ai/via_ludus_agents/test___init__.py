import pytest

import via_ludus.ai.via_ludus_agents as agents_package
from via_ludus.ai import AgentBase
from via_ludus.ai.via_ludus_agents import random_agent


GRAPH_REGISTRIES = (
	"GRAPH_AGENTS",
	"DISTANCE_AGENTS",
	"PATH_AGENTS",
	"VERTEX_CUT_AGENTS",
	"VERTEX_CENTRALITY_AGENTS",
	"EDGE_CENTRALITY_AGENTS",
)


class TestPackageExports:
	def test_all_lists_only_existing_names(self):
		assert all(hasattr(agents_package, name) for name in agents_package.__all__)

	def test_all_has_no_duplicates(self):
		assert len(agents_package.__all__) == len(set(agents_package.__all__))

	def test_star_import_exposes_the_public_api(self):
		namespace = {}

		exec("from via_ludus.ai.via_ludus_agents import *", namespace)

		assert set(agents_package.__all__) <= set(namespace)

	def test_the_registry_is_exported(self):
		assert "VIA_LUDUS_AGENTS" in agents_package.__all__

	def test_the_random_agent_is_exported(self):
		assert "RandomAgent" in agents_package.__all__
		assert agents_package.RandomAgent is random_agent.RandomAgent

	@pytest.mark.parametrize("name", GRAPH_REGISTRIES)
	def test_graph_registries_are_exported_only_with_the_graph_agents(self, name):
		assert (name in agents_package.__all__) == hasattr(agents_package, name)


class TestViaLudusAgents:
	def test_contains_the_random_agent(self):
		name = agents_package.RandomAgent.get_agent_name()

		assert agents_package.VIA_LUDUS_AGENTS[name] is agents_package.RandomAgent

	def test_maps_agent_names_to_registered_agent_classes(self):
		registered = AgentBase.get_agents()

		for name, agent_class in agents_package.VIA_LUDUS_AGENTS.items():
			assert agent_class.get_agent_name() == name
			assert registered[name] is agent_class

	def test_values_are_distinct_classes(self):
		classes = list(agents_package.VIA_LUDUS_AGENTS.values())

		assert len(classes) == len(set(classes))
		assert all(isinstance(cls, type) for cls in classes)

	@pytest.mark.parametrize("name", GRAPH_REGISTRIES)
	def test_graph_agents_are_registered_when_available(self, name):
		if not hasattr(agents_package, name):
			pytest.skip("graph agents are not available")

		registry = getattr(agents_package, name)

		assert registry
		for agent_name, agent_class in registry.items():
			assert agents_package.VIA_LUDUS_AGENTS[agent_name] is agent_class


# ---------------------------------------------------------------------
# Optional agents
#
# Minimax needs tree-forge, NetworkX and SciPy; the graph agents need
# NetworkX. Each is registered only when its dependencies import, and
# the always-available agents never depend on them.
# ---------------------------------------------------------------------

REGISTRATION_CODE = """
	import via_ludus.ai.via_ludus_agents as agents
	from via_ludus.ai import AgentBase

	result["agents"] = sorted(agents.VIA_LUDUS_AGENTS)
	result["all"] = agents.__all__
	result["registered"] = sorted(AgentBase.get_agents())
	result["has_minimax"] = hasattr(agents, "MinimaxAgent")
	result["has_graph_agents"] = hasattr(agents, "GRAPH_AGENTS")
"""


GRAPH_AGENT_NAMES = (
	sorted(agents_package.GRAPH_AGENTS)
	if hasattr(agents_package, "GRAPH_AGENTS")
	else []
)


def registration_warnings(result, extra):
	return [
		warning
		for warning in result["warnings"]
		if "will not be registered" in warning and f'".[{extra}]"' in warning
	]


class TestOptionalAgentsInThisEnvironment:
	def test_minimax_is_exported_only_when_registered(self):
		exported = "MinimaxAgent" in agents_package.__all__
		registered = "Minimax" in agents_package.VIA_LUDUS_AGENTS

		assert exported == registered == hasattr(agents_package, "MinimaxAgent")

	def test_minimax_is_registered_when_its_dependencies_are_installed(self):
		pytest.importorskip("tree_forge")
		pytest.importorskip("networkx")
		pytest.importorskip("scipy")

		assert (
			agents_package.VIA_LUDUS_AGENTS["Minimax"]
			is agents_package.MinimaxAgent
		)


class TestOptionalAgentsWithMissingDependencies:
	def test_without_tree_forge_minimax_alone_is_left_out(self, run_without):
		pytest.importorskip("networkx")
		pytest.importorskip("scipy")

		result = run_without(["tree_forge"], REGISTRATION_CODE)

		assert "Minimax" not in result["agents"]
		assert "Minimax" not in result["registered"]
		assert "MinimaxAgent" not in result["all"]
		assert not result["has_minimax"]
		assert result["has_graph_agents"]
		assert "Mark" in result["agents"]

		(warning,) = registration_warnings(result, "minimax-agents")

		assert "tree-forge" in warning
		assert registration_warnings(result, "graph-agents") == []

	def test_without_scipy_only_the_agents_that_need_it_are_left_out(
		self,
		run_without,
		scipy_graph_agents,
	):
		# The full list of graph agents is only known with SciPy installed.
		pytest.importorskip("networkx")
		pytest.importorskip("scipy")

		without = run_without(["scipy"], REGISTRATION_CODE)
		left_out = set(GRAPH_AGENT_NAMES) - set(without["agents"])

		assert left_out == scipy_graph_agents
		assert "Minimax" not in without["agents"]
		assert set(without["agents"]) == (
			{"Random", "Dijkstra"} | (set(GRAPH_AGENT_NAMES) - scipy_graph_agents)
		)
		assert set(without["registered"]) == set(without["agents"])
		assert without["has_graph_agents"]

	def test_without_scipy_one_warning_names_the_graph_agents_left_out(
		self,
		run_without,
		scipy_graph_agents,
	):
		pytest.importorskip("networkx")

		result = run_without(["scipy"], REGISTRATION_CODE)

		(warning,) = registration_warnings(result, "graph-agents")

		assert warning.startswith("scipy is not installed")
		for name in scipy_graph_agents:
			assert name in warning

		# Minimax is left out too (it orders moves with Mark).
		assert len(registration_warnings(result, "minimax-agents")) == 1

	def test_without_scipy_the_unavailable_agents_can_still_be_imported(
		self,
		run_without,
	):
		pytest.importorskip("networkx")

		result = run_without(["scipy"], """
			from via_ludus import PlayerColor
			from via_ludus.ai.via_ludus_agents import (
				EdgeCurrentFlowBetweennessCentralitySubsetAgent as Mark,
			)
			from via_ludus.utils import OptionalDependencyError

			try:
				Mark(PlayerColor.RED)
			except OptionalDependencyError as exc:
				result["error"] = str(exc)
		""")

		assert "requires scipy" in result["error"]
		assert '".[graph-agents]"' in result["error"]

	def test_without_networkx_neither_minimax_nor_the_graph_agents_register(
		self,
		run_without,
	):
		result = run_without(["networkx"], REGISTRATION_CODE)

		assert result["agents"] == ["Dijkstra", "Random"]
		assert result["registered"] == ["Dijkstra", "Random"]
		assert result["all"] == ["RandomAgent", "ShortestPathAgent", "VIA_LUDUS_AGENTS"]
		assert not result["has_minimax"]
		assert not result["has_graph_agents"]
		assert len(registration_warnings(result, "minimax-agents")) == 1
		assert len(registration_warnings(result, "graph-agents")) == 1

	def test_with_every_dependency_everything_registers_without_warnings(
		self,
		run_without,
	):
		pytest.importorskip("tree_forge")
		pytest.importorskip("networkx")
		pytest.importorskip("scipy")

		result = run_without([], REGISTRATION_CODE)

		assert "Minimax" in result["agents"]
		assert "MinimaxAgent" in result["all"]
		assert result["has_graph_agents"]
		assert registration_warnings(result, "minimax-agents") == []
		assert registration_warnings(result, "graph-agents") == []
