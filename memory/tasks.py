from celery import shared_task

from classroom.models import Session

from .services import create_revision_tasks


@shared_task
def create_due_revision_tasks():
    created = 0
    for session in Session.objects.filter(state__in=["09_HW_ASSIGN", "10_NEXT_REV", "11_HW_CHECK", "12_CH_TEST"]):
        created += len(create_revision_tasks(session))
    return created
