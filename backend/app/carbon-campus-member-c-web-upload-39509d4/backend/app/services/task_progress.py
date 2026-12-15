from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models.activity import Activity
from app.models.carbon_factor import CarbonFactor
from app.models.points_ledger import PointsLedger
from app.models.task import Task, TaskParticipation


def apply_activity_to_tasks(db: Session, activity: Activity) -> list[dict]:
    """审核通过后，把打卡计入已报名且分类匹配的任务。

    规则：
    - 任务分类为「低碳行动」时视为通用任务，任意因子都计入；
    - 任务分类为具体碳因子名时，只计入同名因子；
    - 只有已报名（joined）的参与记录才累计；
    - 达到 target_count 后标记 completed，并且只发放一次任务积分。
    """
    factor = (
        db.query(CarbonFactor)
        .filter(CarbonFactor.id == activity.factor_id)
        .first()
    )
    if not factor:
        return []

    tasks = (
        db.query(Task)
        .filter(
            Task.status == "active",
            Task.category.in_(["低碳行动", factor.name]),
            Task.start_date <= activity.biz_date,
            Task.end_date >= activity.biz_date,
        )
        .all()
    )

    results = []
    for task in tasks:
        part = (
            db.query(TaskParticipation)
            .filter(
                TaskParticipation.task_id == task.id,
                TaskParticipation.user_id == activity.user_id,
            )
            .with_for_update()
            .first()
        )
        if not part or part.status != "joined":
            continue

        part.progress = min(int(part.progress or 0) + 1, task.target_count)
        completed = part.progress >= task.target_count
        points_issued = 0
        if completed:
            part.status = "completed"
            part.completed_at = datetime.now(UTC).replace(tzinfo=None)
            db.add(
                PointsLedger(
                    user_id=activity.user_id,
                    delta=task.points,
                    reason=f"任务达标：{task.title[:90]}",
                    ref_id=task.id,
                )
            )
            points_issued = task.points

        results.append(
            {
                "taskId": task.id,
                "title": task.title,
                "progress": part.progress,
                "targetCount": task.target_count,
                "completed": completed,
                "pointsIssued": points_issued,
            }
        )

    return results
