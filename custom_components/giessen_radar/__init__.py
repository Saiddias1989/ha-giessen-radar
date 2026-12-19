"""Gießen public events for Home Assistant."""
import asyncio
from datetime import datetime, timedelta
import logging

from homeassistant.const import Platform
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .sources import CITY, MATH, ZONE, entries, fetch, selected

LOG = logging.getLogger(__name__)
PLATFORMS = [Platform.SENSOR]


def load_source(source, url):
    return list(entries(source, fetch(url)))


class RadarCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry):
        super().__init__(hass, LOG, config_entry=entry, name="Gießen-Familienradar",
                         update_interval=timedelta(hours=12))

    async def _async_update_data(self):
        sources = {"Stadt Gießen": ("stadt", CITY), "Mathematikum": ("mathe", MATH)}
        outputs = await asyncio.gather(*(
            self.hass.async_add_executor_job(load_source, identifier, url)
            for identifier, url in sources.values()
        ), return_exceptions=True)
        failed = [name for name, result in zip(sources, outputs) if isinstance(result, Exception)]
        live = [result for result in outputs if not isinstance(result, Exception)]
        if not live:
            raise UpdateFailed("Keiner der Gießener Veranstaltungskalender ist erreichbar")
        now = datetime.now(ZONE)
        return {"events": selected(live, now), "checked_at": now.isoformat(),
                "failed_sources": failed}


async def async_setup_entry(hass, entry):
    coordinator = RadarCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
