"""Set up the public Gießen family radar without credentials."""
from homeassistant import config_entries


class GiessenRadarFlow(config_entries.ConfigFlow, domain="giessen_radar"):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id("giessen")
        self._abort_if_unique_id_configured()
        if user_input is not None:
            return self.async_create_entry(title="Gießen-Familienradar", data={})
        return self.async_show_form(step_id="user")
