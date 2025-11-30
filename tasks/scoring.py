from datetime import date

def calculate_score(task, tasks_dict=None, strategy="smart_balance"):
    """
    Smart scoring function.
    Returns numeric score (higher = higher priority).
    """
    score = 0
    today = date.today()

    # Urgency
    due = task.get("due_date")
    if due:
        days_left = (due - today).days
        if days_left < 0:
            score += 120
        elif days_left == 0:
            score += 90
        elif days_left <= 7:
            score += 60
        elif days_left <= 30:
            score += 30
        else:
            score += 10
    else:
        score += 5

    # Importance (1-10)
    imp = task.get("importance") or 5
    score += imp * 8

    # Effort (quick wins get bonus)
    est = task.get("estimated_hours") or 1
    try:
        est = float(est)
    except:
        est = 1.0
    if est <= 1:
        score += 20
    elif est <= 3:
        score += 10
    else:
        score += max(0, 8 - est)

    # Dependencies: tasks that others depend on (direct) get bonus
    dep_count = 0
    if tasks_dict:
        # count how many tasks list this task's id in their dependencies
        tid = task.get("id")
        if tid is not None:
            for other in tasks_dict.values():
                deps = other.get("dependencies") or []
                if tid in deps:
                    dep_count += 1
    score += dep_count * 15

    # Strategy tuning
    if strategy == "fastest_wins":
        # boost short tasks
        if est <= 3:
            score *= 1.25
    elif strategy == "high_impact":
        score *= 1.3
    elif strategy == "deadline_driven":
        score *= 1.2

    return round(score, 2)
