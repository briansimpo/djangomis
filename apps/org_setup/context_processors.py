from .models import Entity


def org_metadata(request):
    org = Entity.objects.first()
    return {"org": org}

