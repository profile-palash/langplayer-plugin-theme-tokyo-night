# Tokyo Night theme for LangPlayer

Tokyo Night colours with the JetBrains Mono font. Colours and font only; no code runs.

Variants: Night, Storm, Light.
Glass used to be a variant here; it is now its own separate Glass theme
add-on, so this theme stays purely Tokyo Night. Pick one in LangPlayer under
**Settings → Look → Theme add-on**, then choose the variant under it
(or under **Settings → Add-ons → Themes**). Choose **Default** there to
go back to the built-in look. The change applies at once, with no restart.

A theme changes colours and font only. Buttons, icons, layout, and corner
shape stay exactly as LangPlayer made them; the existing icons simply take
the theme colours. This add-on contains no code and no icons, and
LangPlayer never runs anything for a theme.

## Font

187,208 bytes: `fonts/JetBrainsMono.ttf` is JetBrains Mono (variable font),
from the official project at https://github.com/JetBrains/JetBrainsMono, copied from the Google Fonts
repository (`ofl/` folder). It is licensed under the SIL Open Font License
1.1; the full licence is in `FONT-LICENSE.txt`. Scripts the font does not
cover (for example Bangla) fall back to a font already on your computer.
Numbers and timecodes keep LangPlayer's system mono font so they stay aligned.

## Colours

Colours follow the Tokyo Night palette by enkia (MIT): https://github.com/enkia/tokyo-night-vscode-theme. The muted text colour is lightened from the editor palette so small text stays readable.

## Licence

The theme manifest and docs are MIT licensed (see `LICENSE`). The font
keeps its own licence above.

## For developers

`python3 test_plugin.py` validates the manifest, colour contrast, and
package contents. `python3 make_release.py` builds the release zip and
`latest.json`. The theme contract is documented in LangPlayer's
`docs/PLUGINS.md`.

## Add-on contract

`plugin.json` declares this add-on's category, capabilities,
languages/hosts, sign-in needs, setup and settings schema version 2
for LangPlayer's pluggable add-on core. The older fields stay, so
LangPlayer 0.1.16 keeps working with it.
