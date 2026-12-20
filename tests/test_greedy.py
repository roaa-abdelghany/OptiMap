import unittest
from src.problem.graph_builder import load_graph
from src.core.config import DATASET_DIR, START, GOAL
from src.algorithms.greedy import greedy_euclidean, greedy_landmark
from src.algorithms.heuristics import build_landmark_distances

class GreedyIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.locations, cls.roads, cls.graph = load_graph(DATASET_DIR)
        cls.landmarks = build_landmark_distances(cls.graph, [START, GOAL])
    def test_both_heuristics_return_valid_costed_routes(self):
        results=[greedy_euclidean(self.graph,self.locations,START,GOAL),greedy_landmark(self.graph,START,GOAL,self.landmarks)]
        for result in results:
            self.assertTrue(result['found'])
            self.assertEqual(result['path'][0],START)
            self.assertEqual(result['path'][-1],GOAL)
            cost=sum(self.graph[u][v] for u,v in zip(result['path'],result['path'][1:]))
            self.assertAlmostEqual(cost,result['path_cost'],places=6)

if __name__=='__main__': unittest.main()
