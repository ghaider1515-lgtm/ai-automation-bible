"""Optional real CPU test for two local models. Keep abstentions in the trace."""
from ask import neural
from library25 import QUESTIONS, pages, policies, answer, retrieve

desk, pdf = policies(), pages()
matrix = [(desk, QUESTIONS[k], target) for k,target in zip(QUESTIONS,[
    "returns-v3","loan-v1","parts-v2",None,None],strict=True)]
matrix += [(pdf,"Where do customers collect repaired devices?","guide-v3 p. 1"),
           (pdf,"Where do reusable shipping boxes belong?","guide-v3 p. 2"),
           (pdf,"Where is the cafeteria?",None)]
enc, generate = neural()
hits = accepted = 0
for chunks, query, target in matrix:
    best = retrieve(query,chunks,enc)
    if target and best[0].source == target:
        hits += 1
    base = answer(query,chunks,enc)
    result = answer(query,chunks,enc,generate)
    if target:
        assert base["citation"].startswith(target)
        if result["citation"]:
            assert result == base
            accepted += 1
    else:
        assert result["citation"] is None
    print(query, "=>", result)
assert accepted > 0
print("First source hits", hits, "of 5. Verified span selections", accepted, "of 5. Holds on negatives 3 of 3.")
