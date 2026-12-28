from .models import Organization


def org_metadata(request):
    org = Organization.objects.first()
    return {"org": org}

