from django.db import models

from djangospice.db.models import FileFields
from djangospice.files.helpers import file_upload_path, get_file_path
from djangospice.utils import get_host_name


class LogoMixin(FileFields):
    """
    An abstract mixin that provides standardized fields, storage paths,
    and property helpers for entities maintaining a logo and favicon.
    """
    LOGO_PATH = file_upload_path(get_file_path("logo"))
    FAVICON_PATH = file_upload_path(get_file_path("favicon"))

    logo = models.ImageField(
        "Logo", 
        upload_to=LOGO_PATH, 
        max_length=255, 
        blank=True, 
        null=True
    )
    favicon = models.ImageField(
        "Favicon", 
        upload_to=FAVICON_PATH, 
        max_length=255, 
        blank=True, 
        null=True
    )

    class Meta:
        abstract = True

    @property
    def logo_url(self) -> str:
        """Returns the relative media URL for the logo asset if present."""
        return self.logo.url if self.logo else ""
    
    @property
    def favicon_url(self) -> str:
        """Returns the relative media URL for the favicon asset if present."""
        return self.favicon.url if self.favicon else ""

    @property
    def logo_full_url(self) -> str:
        """Returns the absolute qualified URL for the logo asset."""
        if self.logo:
            return f"{get_host_name()}{self.logo_url}"
        return ""  
   
    @property
    def favicon_full_url(self) -> str:
        """Returns the absolute qualified URL for the favicon asset."""
        if self.favicon:
            return f"{get_host_name()}{self.favicon_url}"
        return ""
        
