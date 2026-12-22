import argparse
import json

from .index import ROOT, Index
from .rag import K, THRESHOLD, refused, retrieve


def evaluate(index, k=K, threshold=THRESHOLD, destination=ROOT / "eval/results.md"):
    if k < 3:
        raise ValueError("Hit@3 requires k >= 3")
    rows, ranks, refusals = [], [], []
    for line in (ROOT / "data/eval/questions.jsonl").read_text().splitlines():
        case = json.loads(line)
        q, expected = case["question"], case["expected"]
        hits = retrieve(index, q, k)
        blocked = refused(hits, threshold)
        rank = next((i for i, hit in enumerate(hits, 1) if hit.doc_id in expected), 0)
        if expected:
            ranks.append(rank)
            passed = 0 < rank <= 3 and not blocked
        else:
            refusals.append(blocked)
            passed = blocked
        rows.append({"Result": "PASS" if passed else "FAIL", "Question": q,
                     "Expected": ", ".join(expected) or "refuse",
                     "Top": hits[0].doc_id if hits else "—",
                     "Cosine": f"{hits[0].similarity:.3f}" if hits else "—",
                     "Rank": rank or "—", "Refused": "yes" if blocked else "no"})
    metrics = {"Hit@1": ranks.count(1)/len(ranks),
               "Hit@3": sum(0 < r <= 3 for r in ranks)/len(ranks),
               "MRR": sum(1/r for r in ranks if r)/len(ranks),
               "OOS refusal": sum(refusals)/len(refusals)}
    def table(records):
        return "\n".join("| " + " | ".join(map(str, row)) + " |"
                         for row in [records[0].keys(), ["---"]*len(records[0]),
                                     *(r.values() for r in records)])
    report = (f"# SupportLens evaluation\n\nk = {k}, cosine threshold = {threshold}\n\n"
              + table([{key: f"{value:.4f}" for key, value in metrics.items()}])
              + "\n\n" + table(rows) + "\n")
    if destination:
        destination.parent.mkdir(exist_ok=True)
        destination.write_text(report)
    return metrics, rows, report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--k", type=int, default=K)
    parser.add_argument("--threshold", type=float, default=THRESHOLD)
    args = parser.parse_args()
    print(evaluate(Index(), args.k, args.threshold)[2])
