from abc import ABC, abstractmethod

from ...agent import ScoringAgent

from .graph_utils import board_to_player_graph


class GraphAgent(ScoringAgent, ABC):
	# Every graph agent comes with the graph-agents extra. Agents whose
	# NetworkX function computes with SciPy also set
	# required_modules = ("scipy",), so that without SciPy only they are
	# left out.
	required_extra = "graph-agents"

	@property
	@abstractmethod
	def graph_builder(self):
		pass

	@abstractmethod
	def graph_scores(self, graph):
		pass

	def move_scores_from_graph_scores(self, graph, scores):
		return scores

	def evaluate_move_options(self, board, color):
		graph = self.graph_builder(board, color)
		scores = self.graph_scores(graph)

		return self.move_scores_from_graph_scores(
			graph,
			scores,
		)

