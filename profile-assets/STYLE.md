# Personal visual identity — Graphite

Neutral charcoal with warm sage accents, subtle amber, and restrained IDE syntax colors. Designed for a dark-first professional presence, with no oversized banners or decorative stock imagery.

| Role | Color |
| --- | --- |
| Background | `#1E1E1E` |
| Secondary background | `#292929` |
| Border | `#3D3D3D` |
| Primary text | `#EBEBEB` |
| Muted text | `#ADADAD` |
| Primary accent | `#B5CEA8` |
| Secondary accent | `#E5B779` |
| Code names | `#9FC9E5` |
| Code keywords | `#C6A7D8` |
| Strings | `#D9A17E` |

The two profile links use white text and a small external-link indicator on deeper, saturated surfaces: forest green (`#294A3A`) for Portfolio and blue (`#0A568C`) for LinkedIn. They have restrained colored borders and identical dimensions. Sage and syntax colors remain reserved for the editor and analytics. Keep the greeting and short headline. The profile introduces the main professional skill areas, with the project details and CV accessible through the portfolio.

Edit `profile-assets/profile.py` and run `python scripts/render_editor.py` to rebuild the desktop and narrow views, link buttons. The Python source stays readable if the visitor opens the card. GitHub controls the page theme. The editor and charts keep their charcoal backgrounds.

Analytics use the public snapshot in `github-data.json`. To redraw the existing snapshot, run `python scripts/update_profile_stats.py --render-only`.
