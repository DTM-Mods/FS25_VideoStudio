# Light, weather and vehicle lights (LIGHT)
Light presets that set the time of day, the weather and mist for a shot, and put the game's time back afterwards;
the weather on its own; the filmed machine's lights.

## Presets
- **LIGHT-001** Six presets, in this order: golden (golden hour, 18:30, sun), morning (morning mist, 07:15, sun,
  with mist), midday (midday sun, 12:30, sun), overcast (overcast, soft light, 13:00, cloudy), dawn (06:00, sun)
  and night (night, vehicle lights on, 22:45, sun, the vehicle lights on).
- **LIGHT-002** Right Shift + 4 and `vsLight` alone go to the next preset in that order; after night they put the
  game's own time back (see LIGHT-004).
- **LIGHT-003** `vsLight <id> [hour]` sets that preset (at that game hour when given) and answers
  `Light <i>/6: <text>, <HH:MM>`, also shown as the notification `Video Studio: Light ...`. An unknown id answers
  `Unknown light. Use one of: golden, morning, midday, overcast, dawn, night, off`.
- **LIGHT-004** The first preset set remembers the game's day and time; `vsLight off` puts them back (and the
  fog), turns off lights night turned on, and answers `Time is back to where it was (the weather stays)`; with
  nothing remembered it answers `Light: the game's own`.
- **LIGHT-005** A preset sets the time on the same day (hour x 3600000 ms) and updates the lighting at once, then
  sets the weather to the preset's type through the game's weather console command, when that weather type exists
  (else logged and kept).
- **LIGHT-006** Mist (morning): the season's fog with ground fog over the whole day (minutes 0 to 1439) for sunny
  weather, coverage 0.05 to 0.9, 20 m extra height, ground density 0.7, height fog up to 600 m at density 0.35,
  faded in over 1 s. The fog before it is kept and put back by the next preset without mist or by `vsLight off`.
  With no fog in the game the answer ends in ` (no fog in this game)`.
- **LIGHT-007** night turns on the subject's lights (see LIGHT-011); the next preset or `vsLight off` turns off
  only lights night turned on.

## Weather and the machine's lights
- **LIGHT-010** `vsWeather sun|cloudy|rain|snow` sets the weather (any case) and answers `Weather: <name>`; a type
  the game doesn't have answers `Weather not changed (see log)`; `vsWeather` alone answers
  `vsWeather sun|cloudy|rain|snow`.
- **LIGHT-011** `vsVehicleLights on|off|beacon|all` (default on) switches the lights of every vehicle in the
  subject's group: on and all turn on light types 1 to 4 (mask 15), off and beacon turn them off; beacon and all
  turn the beacons on, the others off. It answers `Vehicle lights <mode> (<n> vehicle(s))`; another word answers
  `vsVehicleLights on|off|beacon|all`.
