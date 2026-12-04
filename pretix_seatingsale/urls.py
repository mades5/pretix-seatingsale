from django.urls import path

from pretix.api.urls import event_router, subevent_router

from . import views
from .api import TepivoSeatViewSet

urlpatterns = [
    path(
        "control/organizer/<str:organizer>/seatingsale/",
        views.SeatingPlanList.as_view(),
        name="list",
    ),
    path(
        "control/organizer/<str:organizer>/seatingsale/import/",
        views.SeatingPlanImport.as_view(),
        name="import",
    ),
    path(
        "control/organizer/<str:organizer>/seatingsale/<int:plan>/edit/",
        views.SeatingPlanEdit.as_view(),
        name="edit",
    ),
    path(
        "control/organizer/<str:organizer>/seatingsale/<int:plan>/delete/",
        views.SeatingPlanDelete.as_view(),
        name="delete",
    ),
    path(
        "control/event/<str:organizer>/<str:event>/seatingsale/",
        views.SeatingAssign.as_view(),
        name="assign",
    ),
]

# /api/v1/organizers/<organizer>/events/<event>/[subevents/<id>/]tepivo-seats/
event_router.register(r"tepivo-seats", TepivoSeatViewSet, basename="tepivo-seats")
subevent_router.register(r"tepivo-seats", TepivoSeatViewSet, basename="tepivo-seats")
