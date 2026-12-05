from djangospice.api.router import router
from .viewsets import  GroupViewSet, UserViewSet

router.register_viewset(UserViewSet, basename="user")
router.register_viewset(GroupViewSet, basename="group")
