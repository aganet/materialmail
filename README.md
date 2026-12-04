# MaterialMail

A modern theme for [SnappyMail](https://github.com/the-djmaze/snappymail), built
on Material Design 3. It gives the webmail a clean, current interface: a header
with a large search field, a rounded compose button, pill-shaped folders and a
white inbox card with clear, readable rows.

It is a theme only. SnappyMail's code is not changed, so its updates keep
applying.

![Mailbox with the message beside the list, light](screenshots/inbox-light.png)

| Dark | Compose in a small window |
|---|---|
| ![Mailbox, dark](screenshots/inbox-dark.png) | ![Compose](screenshots/compose-floating-light.png) |

| Compose, dark | One line per message ("No Split") |
|---|---|
| ![Compose, dark](screenshots/compose-floating-dark.png) | ![No Split](screenshots/no-split-light.png) |

| Settings | Login |
|---|---|
| ![Settings](screenshots/settings-light.png) | ![Login](screenshots/login-light.png) |

| Collapsed sidebar | Phone |
|---|---|
| ![Collapsed sidebar](screenshots/collapsed-sidebar-light.png) | <img src="screenshots/phone-inbox-light.png" alt="Phone" width="260"> |

All screenshots show made-up mail from the local test setup in `dev/`.

## What it covers

- Login page, mailbox, message view, compose window, settings, dialogs, menus
  and the admin panel.
- Light and dark, following SnappyMail's own switch in the account menu
  (light, system, dark).
- All three reading layouts (list only, message beside the list, message below
  it) and phone-sized screens.
- A collapsed sidebar that becomes a narrow icon rail.
- Readable rows: 15px text, strong contrast, a blue bar on unread mail, and
  rows tight enough to fit many messages without feeling cramped.
- Modern outline icons (Lucide) in place of SnappyMail's icon font, and a
  sender avatar in the message header.
- No requests to other servers. The font (Roboto) and the icons are files in
  the theme folder. No scripts, no tracking.

## Requirements

- SnappyMail 3.2. I wrote and tested it against 3.2.1.
- A browser that supports the CSS `light-dark()` function: Chrome or Edge 123,
  Firefox 120, Safari 17.5, or newer.

## Install

Copy the folder `themes/MaterialMail` into a folder named `themes` in
SnappyMail's installation root, next to its `index.php` (not inside
`snappymail/v/...`, which an update replaces):

```
<snappymail root>/
  index.php
  snappymail/
  themes/
    MaterialMail/
      styles.css
      fonts/
      images/        (with icons/)
```

With the Docker image (`djmaze/snappymail`), mount it:

```yaml
    volumes:
      - ./themes/MaterialMail:/snappymail/themes/MaterialMail:ro
```

Then choose it:

- for yourself, under Settings, Themes, "Material Mail";
- as the default for everyone, in the admin panel under General, Theme.

SnappyMail caches the compiled theme. After changing the files, clear its
cache folder (`_data_/_default_/cache`).

## Settings that fit the theme

Both are SnappyMail's own settings, under Settings, General. The main
screenshots show the setup I use:

- Layout "Vertical Split": the message opens beside the list. "No Split" shows
  one line per message over the full width instead, and "Horizontal Split"
  puts the message below the list.
- "Compose in a small window at the bottom right": new messages open in a
  small window over the mailbox, so the mail you are answering stays visible.

## Limits

- The message preview text is not shown in the list. SnappyMail puts it in the
  row's tooltip only, where CSS cannot move it.
- The search field is part of the message list, so it leaves the header while
  a message is open in the "No Split" layout or on the settings pages.
- Tested with Chromium only so far.

## Development

`dev/` holds a local setup: SnappyMail with the theme mounted in and GreenMail,
a test mail server, filled with made-up messages. Nothing talks to a real mail
server.

```sh
cd dev && docker compose up -d && cd ..
dev/setup.sh            # point SnappyMail at the test server, select the theme
python3 dev/seed.py     # fill the test mailbox
```

Open http://127.0.0.1:8899 and sign in as `alex@example.test`, password
`secret`.

- `dev/shots.sh <name> [light|dark]` writes screenshots to `screenshots/<name>/`.
- `dev/test.sh` compares the main pages with the reference images in
  `tests/reference/` and fails on a visible difference. `dev/test.sh --update`
  rewrites the references after an intended change.

The theme only overrides selectors that exist in SnappyMail's own styles
(`dev/Styles` in its repository). When a SnappyMail update changes its markup,
`dev/test.sh` shows which pages moved.

## License

The theme is under the MIT license (see `LICENSE`). Two bundled parts keep
their own licenses:

- Roboto, the font: SIL Open Font License 1.1
  (`themes/MaterialMail/fonts/LICENSE-Roboto.txt`).
- Lucide, the icons: ISC license
  (`themes/MaterialMail/images/icons/LICENSE-Lucide.txt`).

This is an independent project, not affiliated with SnappyMail. Material Design
is a design system published by Google; the theme follows its guidelines and
contains none of its code, icons or artwork.
