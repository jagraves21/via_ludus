import warnings

from ...utils.optional_dependencies import OptionalDependencyError
from ..agent import AgentBase

from .random_agent import RandomAgent
from .shortest_path_agent import ShortestPathAgent


VIA_LUDUS_AGENTS = {
	RandomAgent.get_agent_name(): RandomAgent,
	ShortestPathAgent.get_agent_name(): ShortestPathAgent,
}

__all__ = [
	"RandomAgent",
	"ShortestPathAgent",
	"VIA_LUDUS_AGENTS",
]


try:
	from . import graph_agents
	from .graph_agents import (
		OffensiveDistanceAgent,
		DefensiveDistanceAgent,
		CombinedDistanceAgent,
		OffensivePathsAgent,
		DefensivePathsAgent,
		CombinedPathsAgent,
		OffensiveCutAgent,
		DefensiveCutAgent,
		OffensiveOverlapCutAgent,
		DefensiveOverlapCutAgent,
		DegreeCentralityAgent,
		BetweennessCentralityAgent,
		BetweennessCentralitySubsetAgent,
		ClosenessCentralityAgent,
		EigenvectorCentralityAgent,
		EigenvectorNumpyCentralityAgent,
		KatzCentralityAgent,
		KatzNumpyCentralityAgent,
		LoadCentralityAgent,
		CurrentFlowBetweennessCentralityAgent,
		ApproximateCurrentFlowBetweennessCentralityAgent,
		CurrentFlowBetweennessCentralitySubsetAgent,
		CurrentFlowClosenessCentralityAgent,
		InformationCentralityAgent,
		CommunicabilityBetweennessCentralityAgent,
		SubgraphCentralityAgent,
		SubgraphCentralityExpAgent,
		HarmonicCentralityAgent,
		PercolationCentralityAgent,
		SecondOrderCentralityAgent,
		LaplacianCentralityAgent,
		EdgeBetweennessCentralityAgent,
		EdgeBetweennessCentralitySubsetAgent,
		EdgeCurrentFlowBetweennessCentralityAgent,
		EdgeCurrentFlowBetweennessCentralitySubsetAgent,
		EdgeLoadCentralityAgent,
		GRAPH_AGENTS,
		DISTANCE_AGENTS,
		PATH_AGENTS,
		VERTEX_CUT_AGENTS,
		VERTEX_CENTRALITY_AGENTS,
		EDGE_CENTRALITY_AGENTS,
	)

except OptionalDependencyError as exc:
	warnings.warn(
		f"{exc} Graph agents will not be registered.",
		UserWarning,
		stacklevel=2,
	)

else:
	VIA_LUDUS_AGENTS.update(GRAPH_AGENTS)

	_unavailable_graph_agents = {
		name: agent_class
		for name, agent_class in AgentBase.get_unavailable_agents().items()
		if issubclass(agent_class, graph_agents.GraphAgent)
	}

	if _unavailable_graph_agents:
		_missing_modules = sorted({
			module_name
			for agent_class in _unavailable_graph_agents.values()
			for module_name in agent_class.missing_modules()
		})

		warnings.warn(
			f"{', '.join(_missing_modules)} is not installed, so these "
			"graph agents will not be registered: "
			f"{', '.join(sorted(_unavailable_graph_agents))}. Install it "
			'with `pip install -e ".[graph-agents]"` from the repository '
			"root.",
			UserWarning,
			stacklevel=2,
		)

		del _missing_modules

	del _unavailable_graph_agents

	__all__ += [
		"OffensiveDistanceAgent",
		"DefensiveDistanceAgent",
		"CombinedDistanceAgent",
		"OffensivePathsAgent",
		"DefensivePathsAgent",
		"CombinedPathsAgent",
		"OffensiveCutAgent",
		"DefensiveCutAgent",
		"OffensiveOverlapCutAgent",
		"DefensiveOverlapCutAgent",
		"DegreeCentralityAgent",
		"BetweennessCentralityAgent",
		"BetweennessCentralitySubsetAgent",
		"ClosenessCentralityAgent",
		"EigenvectorCentralityAgent",
		"EigenvectorNumpyCentralityAgent",
		"KatzCentralityAgent",
		"KatzNumpyCentralityAgent",
		"LoadCentralityAgent",
		"CurrentFlowBetweennessCentralityAgent",
		"ApproximateCurrentFlowBetweennessCentralityAgent",
		"CurrentFlowBetweennessCentralitySubsetAgent",
		"CurrentFlowClosenessCentralityAgent",
		"InformationCentralityAgent",
		"CommunicabilityBetweennessCentralityAgent",
		"SubgraphCentralityAgent",
		"SubgraphCentralityExpAgent",
		"HarmonicCentralityAgent",
		"PercolationCentralityAgent",
		"SecondOrderCentralityAgent",
		"LaplacianCentralityAgent",
		"EdgeBetweennessCentralityAgent",
		"EdgeBetweennessCentralitySubsetAgent",
		"EdgeCurrentFlowBetweennessCentralityAgent",
		"EdgeCurrentFlowBetweennessCentralitySubsetAgent",
		"EdgeLoadCentralityAgent",
		"GRAPH_AGENTS",
		"DISTANCE_AGENTS",
		"PATH_AGENTS",
		"VERTEX_CUT_AGENTS",
		"VERTEX_CENTRALITY_AGENTS",
		"EDGE_CENTRALITY_AGENTS",
	]

