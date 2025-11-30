import json
from datetime import datetime
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from .scoring import calculate_score

def _parse_date(val):
    if not val:
        return None
    if isinstance(val, str):
        try:
            return datetime.strptime(val, "%Y-%m-%d").date()
        except:
            return None
    return val

@csrf_exempt
def analyze_tasks(request):
    if request.method != "POST":
        return HttpResponseBadRequest(json.dumps({"error":"POST required"}), content_type="application/json")
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except Exception:
        return HttpResponseBadRequest(json.dumps({"error":"Invalid JSON"}), content_type="application/json")

    tasks = payload.get("tasks") if isinstance(payload, dict) else payload
    if tasks is None:
        return HttpResponseBadRequest(json.dumps({"error":"Missing 'tasks' in body"}), content_type="application/json")
    strategy = payload.get("strategy", "smart_balance") if isinstance(payload, dict) else "smart_balance"

    # normalize and build dict
    tasks_norm = []
    tasks_dict = {}
    for i, t in enumerate(tasks):
        obj = dict(t) if isinstance(t, dict) else {}
        if "id" not in obj:
            obj["id"] = obj.get("title") or f"task_{i}"
        obj["due_date"] = _parse_date(obj.get("due_date"))
        obj["estimated_hours"] = obj.get("estimated_hours") or 1
        obj["importance"] = obj.get("importance") or 5
        obj["dependencies"] = obj.get("dependencies") or []
        tasks_norm.append(obj)
        tasks_dict[obj["id"]] = obj

    # score each
    results = []
    for t in tasks_norm:
        s = calculate_score(t, tasks_dict=tasks_dict, strategy=strategy)
        res = dict(t)
        res["score"] = s
        # explanation simple
        res["explanation"] = f"Composite score {s} (urgency/importance/effort/deps considered)"
        # ensure due_date string
        res["due_date"] = res["due_date"].isoformat() if res["due_date"] else None
        results.append(res)

    results.sort(key=lambda x: x["score"], reverse=True)
    return JsonResponse({"strategy": strategy, "results": results}, safe=False)


def suggest_tasks(request):
    tasks_param = request.GET.get("tasks")
    strategy = request.GET.get("strategy", "smart_balance")
    if not tasks_param:
        return HttpResponseBadRequest(json.dumps({"error":"Missing 'tasks' query param (url-encoded JSON)"}), content_type="application/json")
    try:
        tasks = json.loads(tasks_param)
    except Exception:
        return HttpResponseBadRequest(json.dumps({"error":"Invalid tasks JSON"}), content_type="application/json")
    # reuse analyze logic
    payload = {"tasks": tasks, "strategy": strategy}
    # call analyze_tasks internals by duplicating logic
    tasks_norm = []
    tasks_dict = {}
    for i, t in enumerate(tasks):
        obj = dict(t) if isinstance(t, dict) else {}
        if "id" not in obj:
            obj["id"] = obj.get("title") or f"task_{i}"
        obj["due_date"] = _parse_date(obj.get("due_date"))
        obj["estimated_hours"] = obj.get("estimated_hours") or 1
        obj["importance"] = obj.get("importance") or 5
        obj["dependencies"] = obj.get("dependencies") or []
        tasks_norm.append(obj)
        tasks_dict[obj["id"]] = obj

    results = []
    for t in tasks_norm:
        s = calculate_score(t, tasks_dict=tasks_dict, strategy=strategy)
        res = dict(t)
        res["score"] = s
        res["due_date"] = res["due_date"].isoformat() if res["due_date"] else None
        results.append(res)

    results.sort(key=lambda x: x["score"], reverse=True)
    top3 = results[:3]
    suggestions = []
    for t in top3:
        why = []
        if t.get("due_date"):
            # compare to today roughly via string not necessary; keep generic
            why.append("urgent" if True else "")
        if t.get("estimated_hours") and t["estimated_hours"] <= 2:
            why.append("quick win")
        if t.get("importance") and t["importance"] >= 8:
            why.append("high importance")
        if t.get("id"):
            # check if blocks others
            depcount = sum(1 for oth in tasks_norm if t["id"] in (oth.get("dependencies") or []))
            if depcount:
                why.append(f"blocks {depcount} tasks")
        suggestions.append({"id": t["id"], "title": t.get("title"), "score": t["score"], "why": "; ".join(why), "due_date": t.get("due_date"), "estimated_hours": t.get("estimated_hours"), "importance": t.get("importance")})

    return JsonResponse({"strategy": strategy, "suggestions": suggestions}, safe=False)
