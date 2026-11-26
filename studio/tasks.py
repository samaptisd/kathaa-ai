from celery import shared_task

from chapters.models import Chapter

from .services import assign_interventions, recompute_heatmap


@shared_task
def recompute_all_heatmaps():
    count = 0
    for chapter in Chapter.objects.all():
        recompute_heatmap(chapter)
        count += 1
    return count


@shared_task
def apply_heatmap_interventions():
    created = 0
    for chapter in Chapter.objects.all():
        created += assign_interventions(chapter)
    return created
