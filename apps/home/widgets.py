from django.shortcuts import get_object_or_404
from djangospice.widget import Widget, widget, post
from djangospice.notification.publishers import notification_read, notification_read_all
from djangospice.utils import get_template_name

from .services import WorkspaceContextService
from .forms import WorkspaceContextForm
from .apps import namespace


@widget
class OrgContextWidget(Widget):
    template_name = get_template_name("widgets/org_context.html", namespace)
    login_required = True
    
    def get_context_data(self):
        context = super().get_context_data()
        context["form"] = WorkspaceContextForm(request=self.request)
        return context

    def post(self):
        org_unit = self.get_value("org_unit")
        calendar_period = self.get_value("calendar_period")

        try:
            WorkspaceContextService.resolve_user_selection(
                request=self.request,
                user=self.user,
                org_unit_id=org_unit,
                calendar_period_id=calendar_period
            )
        except ValueError as exc:
            return self.refresh().alert(str(exc))

        return self.refresh().success("Context updated successfully")


@widget
class NotificationWidget(Widget):
    template_name = get_template_name("widgets/notification.html", namespace)
    login_required = True
    limit = 10

    def get_context_data(self):
        context = super().get_context_data()

        unread_count = self.user.notifications.unread().count()
        notifications =  self.user.notifications.order_by("-timestamp")[:self.limit]

        context.update({
            "unread_count": unread_count,
            "notifications": notifications,
        })

        return context

    @post
    def mark_all_as_read(self):
        unread_notifications = self.user.notifications.unread()
        if unread_notifications:
            for notification in unread_notifications:
                notification.mark_as_read()
            notification_read_all(self.user)
        return self.response()
        
    @post
    def mark_as_read(self):
        notification = get_object_or_404(
            self.user.notifications,
            id=self.request.GET.get("id"),
        )

        if notification.unread:
            notification.mark_as_read()
            notification_read(notification)
        return self.response()

      
@widget
class UserProfileWidget(Widget):
    template_name = get_template_name("widgets/user_profile.html", namespace)
    login_required = True
