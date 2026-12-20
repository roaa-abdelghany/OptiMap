import unittest
from src.algorithms.astar import search
from src.algorithms.heuristics import build_landmark_heuristic, build_euclidean_heuristic
from src.algorithms.ucs import search as ucs

class AStarHeuristicTests(unittest.TestCase):
    def setUp(self):
        self.graph={'S':{'A':2.0,'B':1.0},'A':{'S':2.0,'G':2.0},'B':{'S':1.0,'G':5.0},'G':{'A':2.0,'B':5.0}}
        self.locations=[{'location_id':n,'x_km':x,'y_km':0} for n,x in [('S',0),('A',1),('B',0.5),('G',2)]]
    def test_euclidean_builder_callable_and_zero_at_goal(self):
        h=build_euclidean_heuristic(self.locations,'G',self.graph)
        self.assertTrue(callable(h)); self.assertEqual(h('G'),0.0)
    def test_landmark_builder_callable_and_zero_at_goal(self):
        h=build_landmark_heuristic(self.graph,'G')
        self.assertTrue(callable(h)); self.assertEqual(h('G'),0.0)
    def test_both_astar_costs_match_ucs(self):
        target=ucs(self.graph,'S','G')['path_cost']
        for h in [build_euclidean_heuristic(self.locations,'G',self.graph),build_landmark_heuristic(self.graph,'G')]:
            self.assertAlmostEqual(search(self.graph,'S','G',h)['path_cost'],target)

if __name__=='__main__': unittest.main()
