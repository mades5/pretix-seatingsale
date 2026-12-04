"""Read-only REST route for tills: every seat of an event or date at once.

pretix' own ``seats/`` list is paginated with 50 entries per page, which makes a
hall of a few hundred seats cost many requests. This route answers with all
seats in one response, together with the sales rules of the products mapped to
them. Access is the same as for ``seats/``: pretix' event permission check.
"""
from rest_framework import viewsets
from rest_framework.exceptions import NotFound
from rest_framework.response import Response

from pretix.base.models import Seat, SubEvent


class TepivoSeatViewSet(viewsets.ViewSet):
    def _seat_queryset(self, subevent_id):
        event = self.request.event
        if "pretix_seatingsale" not in event.get_plugins():
            raise NotFound("The plugin is not enabled for this event")
        if event.has_subevents != (subevent_id is not None):
            raise NotFound(
                "Please use the subevent-specific endpoint" if event.has_subevents
                else "This event has no subevents"
            )
        subevent = None
        if subevent_id is not None:
            try:
                subevent = event.subevents.get(pk=subevent_id)
            except SubEvent.DoesNotExist:
                raise NotFound("Subevent not found")
        # The same annotation as pretix' seat API, so both agree on occupation.
        return Seat.annotated(
            event_id=event.pk,
            subevent=subevent,
            qs=(subevent or event).seats.all(),
            annotate_ids=True,
            minimal_distance=event.settings.seating_minimal_distance,
            distance_only_within_row=event.settings.seating_distance_only_within_row,
        )

    def list(self, request, *args, **kwargs):
        qs = self._seat_queryset(kwargs.get("subevent"))
        seats = [
            {
                "seat_guid": row["seat_guid"],
                "zone_name": row["zone_name"],
                "row_name": row["row_name"],
                "row_label": row["row_label"],
                "seat_number": row["seat_number"],
                "seat_label": row["seat_label"],
                "product": row["product_id"],
                "blocked": row["blocked"],
                "orderposition": row["orderposition_id"],
                "cartposition": row["cartposition_id"],
                "voucher": row["voucher_id"],
            }
            for row in qs.order_by("sorting_rank", "seat_guid").values(
                "seat_guid", "zone_name", "row_name", "row_label",
                "seat_number", "seat_label", "product_id", "blocked",
                "orderposition_id", "cartposition_id", "voucher_id",
            )
        ]
        items = request.event.items.filter(
            pk__in={s["product"] for s in seats if s["product"]}
        ).prefetch_related("limit_sales_channels")
        return Response({
            "seats": seats,
            "items": [
                {
                    "id": item.pk,
                    "require_voucher": item.require_voucher,
                    "all_sales_channels": item.all_sales_channels,
                    "limit_sales_channels": [
                        c.identifier for c in item.limit_sales_channels.all()
                    ],
                }
                for item in items
            ],
        })
