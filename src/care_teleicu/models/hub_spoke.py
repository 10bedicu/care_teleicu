from django.db import models
from django.db.models import IntegerChoices
from django.db.models import CheckConstraint, UniqueConstraint
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from care.utils.models.base import BaseModel


class HubRelationship(IntegerChoices):
    REGULAR_HUB = 1, _("Regular Hub")
    TELE_ICU_HUB = 2, _("Tele ICU Hub")


# making sure A -> B -> C -> A does not happen
def check_if_spoke_is_not_ancestor(base_id: int, spoke_id: int):
    ancestors_of_base = FacilityHubSpoke.objects.filter(spoke_id=base_id).values_list(
        "hub_id", flat=True
    )
    if spoke_id in ancestors_of_base:
        msg = "This facility is already an ancestor hub"
        raise ValidationError(msg)
    for ancestor in ancestors_of_base:
        check_if_spoke_is_not_ancestor(ancestor, spoke_id)


class FacilityHubSpoke(BaseModel):
    hub = models.ForeignKey("facility.Facility", on_delete=models.CASCADE, related_name="teleicu_spokes")
    spoke = models.ForeignKey("facility.Facility", on_delete=models.CASCADE, related_name="teleicu_hubs")
    relationship = models.IntegerField(
        choices=HubRelationship.choices, default=HubRelationship.REGULAR_HUB
    )

    class Meta:
        constraints = [
            # Ensure hub and spoke are not the same
            CheckConstraint(
                condition=~models.Q(hub=models.F("spoke")),
                name="teleicu_hub_and_spoke_not_same",
            ),
            # bidirectional uniqueness
            UniqueConstraint(
                fields=["hub", "spoke"],
                name="teleicu_unique_hub_spoke",
                condition=models.Q(deleted=False),
            ),
            UniqueConstraint(
                fields=["spoke", "hub"],
                name="teleicu_unique_spoke_hub",
                condition=models.Q(deleted=False),
            ),
        ]

    def save(self, *args, **kwargs):
        check_if_spoke_is_not_ancestor(self.hub.id, self.spoke.id)
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"Hub: {self.hub.name} Spoke: {self.spoke.name}"
