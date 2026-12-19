"""Expose the selected public events and source status to dashboard cards."""
from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([RadarSensor(entry.runtime_data)])


class RadarSensor(CoordinatorEntity, SensorEntity):
    _attr_name = 'Gießen Familienradar'
    _attr_unique_id = 'giessen_radar_familienausfluege'
    _attr_icon = 'mdi:map-marker-star'

    @property
    def native_value(self):
        return len(self.coordinator.data['events'])

    @property
    def extra_state_attributes(self):
        return self.coordinator.data
