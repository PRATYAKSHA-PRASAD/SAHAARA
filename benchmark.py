"""Synthetic fixtures only. Each positive requires an exact three-field match."""
import os
os.environ.setdefault('GROQ_API_KEY','')  # Keep checks local and deterministic.
from app import draft

CLEAR = [
    ('Patna Junction par 3 kambal chahiye', 'Patna Junction', 'Blankets', 3),
    ('Gandhi Maidan needs 2 meals', 'Gandhi Maidan', 'Meals', 2),
    ('Danapur 4 beds', 'Danapur', 'Shelter beds', 4),
    ('Kankarbagh 1 blanket', 'Kankarbagh', 'Blankets', 1),
    ('पटना जंक्शन पर ३ कंबल', 'Patna Junction', 'Blankets', 3),
    ('गांधी मैदान दो भोजन', 'Gandhi Maidan', 'Meals', 2),
    ('दानापुर में एक बिस्तर', 'Danapur', 'Shelter beds', 1),
    ('Kankarbagh mein teen kambal', 'Kankarbagh', 'Blankets', 3),
    ('कंकड़बाग में ४ कम्बल', 'Kankarbagh', 'Blankets', 4),
    ('Danapur two shelter beds', 'Danapur', 'Shelter beds', 2),
]
UNCLEAR = [
    'Danapur 3 blankets nahi chahiye', 'Danapur no 2 meals',
    'Danapur २ कंबल नहीं', 'Patna Junction or Danapur 3 blankets',
    'Danapur 1 blanket 2 meals', 'Danapur 2 or 3 meals',
    'Kankarbagh bedding 2', 'Danapur meals', '3 blankets',
    'Danapur -3 blankets', 'Danapur 0 beds', 'Danapur 1000001 meals',
    'Danapur 2.5 meals', 'Danapur 2 or three meals',
    'Danapur शायद 3 कंबल', 'दानापुर या कंकड़बाग दो भोजन',
]

def predict(message):
    try:
        return draft(message)
    except ValueError:
        return None

if __name__ == '__main__':
    print('Exact', sum(predict(m)==dict(area=a,kind=k,qty=q) for m,a,k,q in CLEAR), '/', len(CLEAR))
    print('Deferred', sum(predict(m) is None for m in UNCLEAR), '/', len(UNCLEAR))
