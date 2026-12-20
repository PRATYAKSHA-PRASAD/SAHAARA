"""Explicit local integration test. Run with SAHAARA_SAM set to wsl or 1."""
import unittest
import os
os.environ.setdefault('GROQ_API_KEY','')  # Keep checks local and deterministic.
import app
import test_app


class Rehearsal(test_app.Flow):
    def test_demo(self):
        # Flow isolates the database and disables SAM. Restore the selected
        # runtime for this one test, leaving ordinary unit tests offline.
        app.SAM = True
        case = self.new()
        result = self.post('accept', case, True)
        self.assertEqual(result['engine'], 'SAM local verified')
        self.assertEqual(self.post('desk', {}, True)[0]['partner'], 2)
        self.post('resolve', case, True)
        self.assertEqual(self.post('track', case)['status'], 'Resolved')
        self.test_shortage()
        self.assertEqual(self.post('inventory',{},True)[1]['stock'], 9)
        issue=self.new('Street waste',1)
        routed=self.post('publish',issue,True)
        self.assertEqual(routed['engine'],'SAM local verified')
        self.assertEqual(routed['desk'],'Sanitation desk')
        print('Route verified. Street waste to fictional Sanitation desk.')
        print('Resolved. Shortage in Review. River Hub has 9 left.')


if __name__ == '__main__':
    if not app.SAM:
        raise SystemExit('Set SAHAARA_SAM to wsl or 1 before this check.')
    unittest.main(defaultTest='Rehearsal.test_demo')
