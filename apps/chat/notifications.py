from djangospice.exec.decorators import executable, post
from djangospice.notification import Notification, Actionable
from djangospice.notification.messages import DatabaseMessage
from djangospice.queues import ShouldQueue
from djangospice.http.shortcuts import response
 

@executable
class FriendRequest(Notification, Actionable, ShouldQueue):
    login_required = True

    def to_database(self, user):
        return (
            DatabaseMessage()
            .with_title("New Friend Request")
            .with_body("You have receieved a new friend request")
        )

    @post
    def confirm(self):
        self.action_completed()
        return response("Confirmed")

    @post
    def reject(self):
        self.action_completed()
        return response("Rejected")